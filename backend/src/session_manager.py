import os
import uuid
import shutil
import fitz
from src.transcript_parser import TranscriptParser
from src.cleaner import SpeechCleaner
from src.aligner import ContentAligner
from src.pdf_engine import PDFEngine

class SessionManager:
    def __init__(self, storage_dir="backend/files"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def create_session(self, name):
        session_id = str(uuid.uuid4())
        session_dir = os.path.join(self.storage_dir, session_id)
        os.makedirs(os.path.join(session_dir, "pdfs"), exist_ok=True)
        os.makedirs(os.path.join(session_dir, "transcripts"), exist_ok=True)
        os.makedirs(os.path.join(session_dir, "output"), exist_ok=True)
        
        # Metadata file could be useful, but for now just directory existence is enough
        # We might want to store the mapping of order.
        return session_id

    def list_sessions(self):
        # Naive listing
        sessions = []
        if not os.path.exists(self.storage_dir):
            return []
            
        for sid in os.listdir(self.storage_dir):
            path = os.path.join(self.storage_dir, sid)
            if os.path.isdir(path):
                sessions.append(sid)
        return sessions

    def save_file(self, session_id, file_obj, filename, file_type):
        """
        file_type: 'pdf' or 'transcript'
        """
        target_dir = os.path.join(self.storage_dir, session_id, f"{file_type}s")
        save_path = os.path.join(target_dir, filename)
        
        with open(save_path, "wb") as f:
            shutil.copyfileobj(file_obj, f)
        return save_path

    def process_session(self, session_id):
        session_dir = os.path.join(self.storage_dir, session_id)
        pdf_dir = os.path.join(session_dir, "pdfs")
        transcript_dir = os.path.join(session_dir, "transcripts")
        output_dir = os.path.join(session_dir, "output")

        # 1. Gather files (Sorted implicitly by name? Or creation? Let's sort by name for determinism)
        pdf_files = sorted([os.path.join(pdf_dir, f) for f in os.listdir(pdf_dir) if f.endswith(".pdf")])
        transcript_files = sorted([
            os.path.join(transcript_dir, f) for f in os.listdir(transcript_dir) 
            if f.endswith(".vtt") or f.endswith(".txt")
        ])

        if not pdf_files or not transcript_files:
            raise ValueError("Missing PDF or Transcript files")

        # 2. Concatenate PDFs
        merged_pdf_path = os.path.join(session_dir, "merged.pdf")
        self._merge_pdfs(pdf_files, merged_pdf_path)

        # 3. Parse & Clean & Merge Transcripts
        parser = TranscriptParser()
        cleaner = SpeechCleaner()
        
        all_segments = []
        
        # We treat multiple transcripts as a continuous sequence.
        # We just assume they are in order.
        # Note: If timestamps reset in each VTT, we need to offset them?
        # A VTT usually starts at 0. But if it's a split recording, does it?
        # Assumption: Each VTT starts at 0. So we need to offset by the DURATION of the previous one.
        # BUT, we don't know the exact duration unless the VTT has a header or we take the last end time.
        
        current_offset = 0.0
        for t_file in transcript_files:
            if t_file.endswith(".vtt"):
                segments = parser.parse_vtt(t_file)
            elif t_file.endswith(".txt"):
                segments = parser.parse_txt(t_file)
            else:
                continue

            cleaned = cleaner.clean_segments(segments)
            
            if not cleaned:
                continue

            # Apply offset
            # Only apply offset if segments have timestamps
            # For TXT files, start/end are None, so we skip calculation but maybe increment offset?
            # Creating mixed timeline is tricky. 
            # If TXT follows VTT -> TXT has no time.
            # If VTT follows TXT -> VTT needs offset? 
            # If TXT has no duration, we don't know how much to offset!
            # Let's assume for now mixed usage is rare or we just don't offset if indeterminate.
            
            has_timestamps = any(s['start'] is not None for s in cleaned)
            
            if has_timestamps:
                for seg in cleaned:
                    if seg['start'] is not None:
                         seg['start'] += current_offset
                    if seg['end'] is not None:
                         seg['end'] += current_offset
                
                # Update offset for next file
                last_end = cleaned[-1]['end']
                if last_end is not None:
                    current_offset = last_end + 1.0
            
            all_segments.extend(cleaned) 

        # 4. Alignment
        aligner = ContentAligner()
        slide_texts = aligner.extract_slide_text(merged_pdf_path)
        alignment = aligner.align_transcript(all_segments, slide_texts)
        
        # 5. Generate Annotated PDF (Merged)
        pdf_engine = PDFEngine()
        annotated_merged_path = os.path.join(output_dir, "merged_annotated.pdf")
        
        temp_extended = os.path.join(session_dir, "temp_extended.pdf")
        pdf_engine.extend_canvas(merged_pdf_path, temp_extended)
        pdf_engine.add_annotations(temp_extended, alignment, match_output_path=annotated_merged_path)

        # 6. Split back?
        # The user might want individual PDFs back.
        # We need to know the page counts of original PDFs.
        
        generated_files = []
        
        current_page = 0
        doc_merged = fitz.open(annotated_merged_path)
        
        for i, original_pdf in enumerate(pdf_files):
            orig_doc = fitz.open(original_pdf)
            page_count = len(orig_doc)
            orig_doc.close()
            
            # Extract pages from current_page to current_page + page_count
            out_doc = fitz.open()
            out_doc.insert_pdf(doc_merged, from_page=current_page, to_page=current_page + page_count - 1)
            
            filename = os.path.basename(original_pdf).replace(".pdf", "_annotated.pdf")
            out_path = os.path.join(output_dir, filename)
            out_doc.save(out_path)
            out_doc.close()
            
            generated_files.append(out_path)
            current_page += page_count
            
        doc_merged.close()
        return generated_files

    def _merge_pdfs(self, file_paths, output_path):
        doc = fitz.open()
        for path in file_paths:
            doc.insert_pdf(fitz.open(path))
        doc.save(output_path)
        doc.close()
