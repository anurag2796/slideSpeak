import re

class SpeechCleaner:
    def __init__(self):
        # Basic list of filler words/phrases
        self.fillers = [
            r'\buh\b', r'\bum\b', r'\bah\b', r'\ber\b',
            r'\blike\b', r'\byou know\b', r'\bi mean\b',
            r'\bactually\b', r'\bbasically\b', r'\bsort of\b',
            r'\bkind of\b', r'\bright\?'
        ]
        self.pattern = re.compile('|'.join(self.fillers), re.IGNORECASE)

    def clean_text(self, text):
        """
        Removes filler words and cleans up whitespace.
        """
        # Remove repeated words (e.g., "the the") - optional, but good for speech
        text = re.sub(r'\b(\w+)( \1\b)+', r'\1', text, flags=re.IGNORECASE)
        
        # Remove fillers
        text = self.pattern.sub('', text)
        
        # Collapse multiple spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text

    def clean_segments(self, segments):
        """
        Cleans the 'text' field in a list of segments.
        """
        cleaned_segments = []
        for seg in segments:
            new_text = self.clean_text(seg['text'])
            if new_text: # Only keep if text remains
                seg['text'] = new_text
                cleaned_segments.append(seg)
        return cleaned_segments
