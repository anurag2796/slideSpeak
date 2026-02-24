import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from backend.src.transcript_parser import TranscriptParser
from backend.src.cleaner import SpeechCleaner
from backend.src.aligner import ContentAligner
from backend.src.pdf_engine import PDFEngine

def reproduce():
    # Paths based on previous `find_by_name`
    base_dir = os.path.dirname(__file__)
    data_dir = os.path.join(base_dir, '../data')
    
    pdf_path = os.path.join(data_dir, 'slidesPdf/lecture_1_part_1.pdf')
    txt_path = os.path.join(data_dir, 'slidesTranscript/CSCI731-Lecture1.txt')
    output_path = os.path.join(base_dir, 'repro_output.pdf')

    if not os.path.exists(pdf_path):
        print(f"PDF not found: {pdf_path}")
        return
    if not os.path.exists(txt_path):
        print(f"TXT not found: {txt_path}")
        return

    print(f"Processing {pdf_path} and {txt_path}...")

    # Parser
    parser = TranscriptParser()
    segments = parser.parse_txt(txt_path)
    print(f"Parsed {len(segments)} segments from TXT.")
    if len(segments) > 0:
        print(f"Sample Source Text: {segments[0]['text'][:50]}...")

    # Cleaner
    cleaner = SpeechCleaner()
    cleaned = cleaner.clean_segments(segments)
    print(f"Cleaned {len(cleaned)} segments.")

    # Aligner
    aligner = ContentAligner()
    slide_texts = aligner.extract_slide_text(pdf_path)
    print(f"Extracted text from {len(slide_texts)} slides.")
    
    for i, text in enumerate(slide_texts):
        print(f"--- Slide {i} Text Sample ---")
        print(text[:100].replace('\n', ' '))
        print("-----------------------------")

    alignment = aligner.align_transcript(cleaned, slide_texts)
    print(f"Alignment keys (slides with matches): {list(alignment.keys())}")
    
    if not alignment:
        print("FAILURE: No persistent matches found.")
    else:
        for slide_idx, text_list in alignment.items():
            print(f"Slide {slide_idx} matches: {len(text_list.split())} words approx.")

    # Render
    print("Rendering...")
    engine = PDFEngine()
    temp_extended = output_path.replace(".pdf", "_temp.pdf")
    engine.extend_canvas(pdf_path, temp_extended)
    engine.add_annotations(temp_extended, alignment, match_output_path=output_path)
    print(f"Done. Output at {output_path}")

if __name__ == "__main__":
    reproduce()
