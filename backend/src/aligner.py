import fitz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class ContentAligner:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')

    def extract_slide_text(self, pdf_path):
        """
        Extracts text from each page of the PDF.
        Returns a list of strings, where index is page number.
        """
        doc = fitz.open(pdf_path)
        slide_texts = []
        for page in doc:
            text = page.get_text()
            slide_texts.append(text)
        return slide_texts

    def align_transcript(self, transcription_segments, slide_texts):
        """
        Aligns transcript segments to slides.
        transcription_segments: list of dicts {'text': '...', ...}
        slide_texts: list of strings (slide content)
        
        Returns: dict {page_num: text_blob}
        """
        if not slide_texts:
            return {}

        # create corpus from slides
        # We need to fit vectorizer on both slides and transcript to ensure vocabulary coverage
        # But usually fitting on slides is enough if they have the keywords. 
        # Better: fit on concatenated slides + transcript.
        
        transcript_full_text = " ".join([seg['text'] for seg in transcription_segments])
        corpus = slide_texts + [transcript_full_text]
        
        self.vectorizer.fit(corpus)
        
        # Vectorize slides
        slide_vectors = self.vectorizer.transform(slide_texts)
        
        # Assign segments
        # We can assign per segment, but short segments are noisy.
        # Let's try to group segments or just smooth the result.
        
        aligned_content = {i: [] for i in range(len(slide_texts))}
        
        # Simple Logic: Max Similarity
        # Enhancement: Window based? 
        # Let's stick to segment-based for now.
        
        for seg in transcription_segments:
            text = seg['text']
            if not text.strip():
                continue
                
            seg_vector = self.vectorizer.transform([text])
            
            # Calculate similarity against all slides
            similarities = cosine_similarity(seg_vector, slide_vectors).flatten()
            
            # Find best match
            best_slide_idx = np.argmax(similarities)
            score = similarities[best_slide_idx]
            
            # Threshold? If score is too low, maybe it belongs to the previous slide?
            # Or just ignore?
            # For now, simplistic assignment.
            
            # Formatted text with timestamp?
            # " [00:12] The text... "
            formatted_text = f"[{self._format_time(seg['start'])}] {text}"
            aligned_content[best_slide_idx].append(formatted_text)
            
        # Join the list of strings for each slide
        final_alignment = {k: "\n\n".join(v) for k, v in aligned_content.items() if v}
        
        return final_alignment

    def _format_time(self, seconds):
        if seconds is None:
            return "" # No timestamp for text files
        m, s = divmod(seconds, 60)
        return f"{int(m):02d}:{int(s):02d}"
