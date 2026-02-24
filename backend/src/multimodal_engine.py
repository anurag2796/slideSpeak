"""Multimodal engine for analyzing slides with vision models."""

import ollama
import hashlib
from typing import Dict, Optional
from .config import MultimodalConfig
from .prompts import get_prompt
from .utils.image_utils import ImageProcessor
from .utils.cache import MultimodalCache


class MultimodalEngine:
    """Handles interaction with local multimodal models via Ollama."""
    
    def __init__(self, config: MultimodalConfig):
        """
        Initialize multimodal engine.
        
        Args:
            config: Configuration for multimodal processing
        """
        self.config = config
        self.image_processor = ImageProcessor()
        
        if config.cache_enabled:
            self.cache = MultimodalCache(config.cache_dir)
        else:
            self.cache = None
    
    def generate_notes_for_slide(
        self,
        page,  # fitz.Page
        transcript_text: str,
        page_num: int,
        total_pages: int,
        topic_hint: str = ""
    ) -> Dict[str, str]:
        """
        Generate notes for a single slide using multimodal analysis.
        
        Args:
            page: PyMuPDF page object
            transcript_text: Aligned transcript for this slide
            page_num: Current page number (1-indexed)
            total_pages: Total number of pages
            topic_hint: Optional topic hint for context
            
        Returns:
            Dictionary with 'summary', 'annotation', and 'confidence' keys
        """
        # Render slide to image
        slide_image = self.image_processor.render_slide_to_image(
            page,
            self.config.max_image_dimension,
            self.config.image_quality
        )
        
        # Check cache first
        if self.cache:
            cache_key = self.cache.get_cache_key(slide_image, transcript_text, self.config.model)
            cached_result = self.cache.get(cache_key)
            
            if cached_result:
                return cached_result
        
        # Detect slide type for appropriate prompt
        slide_type = self.image_processor.detect_slide_type(page)
        
        # Generate prompt
        prompt = get_prompt(
            slide_type,
            page_num=page_num,
            total_pages=total_pages,
            topic_hint=topic_hint,
            transcript_text=transcript_text[:1000]  # Limit transcript length
        )
        
        # Call Ollama
        try:
            response = ollama.chat(
                model=self.config.model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt,
                        'images': [slide_image]
                    }
                ],
                options={
                    'temperature': self.config.temperature,
                }
            )
            
            # Parse response
            result = self._parse_response(response['message']['content'])
            
            # Cache result
            if self.cache:
                self.cache.set(cache_key, result)
            
            return result
            
        except Exception as e:
            # Return fallback on error
            return {
                'summary': f"Error processing slide {page_num}: {str(e)}",
                'annotation': "Processing error",
                'confidence': 0.0
            }
    
    def _parse_response(self, response_text: str) -> Dict[str, str]:
        """
        Parse model response into structured format.
        
        Args:
            response_text: Raw response from model
            
        Returns:
            Dictionary with summary and annotation
        """
        lines = response_text.strip().split('\n')
        
        summary = ""
        annotation = ""
        
        # Simple parsing (adjust based on actual model output)
        for i, line in enumerate(lines):
            line_lower = line.strip().lower()
            
            if 'summary' in line_lower and ':' in line:
                # Next lines are summary
                summary_lines = []
                for j in range(i+1, min(i+4, len(lines))):
                    if 'annotation' in lines[j].lower():
                        break
                    summary_lines.append(lines[j].strip())
                summary = ' '.join(summary_lines)
            
            if 'annotation' in line_lower and ':' in line:
                # Next line is annotation, or extract from same line
                if ':' in line:
                    # Try to extract from same line
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        annotation = parts[1].strip()
                # Otherwise get next line
                if not annotation and i+1 < len(lines):
                    annotation = lines[i+1].strip()
        
        # Fallback: use entire response
        if not summary:
            # Use first 3 sentences as summary
            sentences = response_text.split('.')
            summary = '. '.join(sentences[:3]).strip()
            if not summary.endswith('.'):
                summary += '.'
        
        if not annotation:
            # Extract first sentence as annotation
            annotation = response_text.split('.')[0][:50].strip()
        
        # Limit annotation length
        words = annotation.split()
        if len(words) > self.config.annotation_max_words:
            annotation = ' '.join(words[:self.config.annotation_max_words]) + '...'
        
        return {
            'summary': summary,
            'annotation': annotation,
            'confidence': 0.8  # Could be extracted from model if available
        }
    
    def should_use_multimodal(
        self,
        page,  # fitz.Page
        text_confidence: float,
        config: MultimodalConfig
    ) -> bool:
        """
        Decide whether to use multimodal processing for this slide.
        
        Args:
            page: PyMuPDF page object
            text_confidence: Confidence score from text-only alignment
            config: Configuration
            
        Returns:
            True if multimodal processing should be used
        """
        # Force multimodal if explicitly requested
        if config.force_multimodal:
            return True
        
        # Use vision model if text alignment is uncertain
        if text_confidence < config.confidence_threshold:
            return True
        
        # Use vision model if slide has complex visuals
        if self.image_processor.has_complex_visuals(page):
            return True
        
        # Otherwise, use fast text-only alignment
        return False
    
    def batch_process_slides(
        self,
        pages: list,
        transcripts: list,
        topic_hint: str = "",
        show_progress: bool = True
    ) -> list:
        """
        Process multiple slides with progress tracking.
        
        Args:
            pages: List of PyMuPDF page objects
            transcripts: List of transcript texts
            topic_hint: Optional topic hint
            show_progress: Whether to show progress bar
            
        Returns:
            List of result dictionaries
        """
        results = []
        total = len(pages)
        
        if show_progress:
            from tqdm import tqdm
            iterator = tqdm(
                zip(pages, transcripts),
                total=total,
                desc="Processing slides"
            )
        else:
            iterator = zip(pages, transcripts)
        
        for i, (page, transcript) in enumerate(iterator):
            result = self.generate_notes_for_slide(
                page=page,
                transcript_text=transcript,
                page_num=i+1,
                total_pages=total,
                topic_hint=topic_hint
            )
            results.append(result)
        
        return results
