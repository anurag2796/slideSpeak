import webvtt

class TranscriptParser:
    def __init__(self):
        pass

    def parse_vtt(self, file_path):
        """
        Parses a VTT file and returns a list of segments.
        Each segment is a dict: {'start': float, 'end': float, 'text': str}
        """
        segments = []
        try:
            for caption in webvtt.read(file_path):
                # Clean up newlines in text
                text = caption.text.replace('\n', ' ').strip()
                segments.append({
                    'start': caption.start_in_seconds if hasattr(caption, 'start_in_seconds') else self._timestamp_to_seconds(caption.start),
                    'end': caption.end_in_seconds if hasattr(caption, 'end_in_seconds') else self._timestamp_to_seconds(caption.end),
                    'text': text
                })
        except Exception as e:
            print(f"Error parsing VTT: {e}")
            # Fallback or re-raise depending on requirements. 
            # For now, let's return partial or empty list.
            raise e
            
        return segments

    def _timestamp_to_seconds(self, timestamp):
        # Fallback helper if library version behaves efficiently
        # Format HH:MM:SS.mmm or MM:SS.mmm
        parts = timestamp.split(':')
        seconds = 0
        if len(parts) == 3:
            seconds += float(parts[0]) * 3600
            seconds += float(parts[1]) * 60
            seconds += float(parts[2])
        elif len(parts) == 2:
            seconds += float(parts[0]) * 60
            seconds += float(parts[1])
        return seconds

    def parse_txt(self, file_path):
        """
        Parses a TXT file and returns a list of segments.
        Segments are created from non-empty blocks of text (paragraphs).
        Timestamps are None.
        """
        segments = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split by newlines to find paragraphs/captions
            # We assume each line in the TXT is a meaningful segment
            blocks = content.split('\n')
            for block in blocks:
                text = block.strip()
                if text:
                    segments.append({
                        'start': None,
                        'end': None,
                        'text': text
                    })
        except Exception as e:
            print(f"Error parsing TXT: {e}")
            raise e
            
        return segments
