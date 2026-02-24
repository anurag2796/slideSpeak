"""Utilities for image processing and slide type detection."""

import fitz
from PIL import Image
import io
import base64


class ImageProcessor:
    """Utilities for processing slide images."""
    
    @staticmethod
    def render_slide_to_image(page: fitz.Page, max_dimension: int = 1024, quality: int = 85) -> bytes:
        """
        Render PDF page to optimized JPEG.
        
        Args:
            page: PyMuPDF page object
            max_dimension: Maximum width or height in pixels
            quality: JPEG quality (0-100)
            
        Returns:
            JPEG image as bytes
        """
        # Calculate scale factor
        rect = page.rect
        scale = max_dimension / max(rect.width, rect.height)
        scale = min(scale, 1.0)  # Don't upscale
        
        # Render page to pixmap
        mat = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        
        # Convert to PIL Image for compression
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        
        # Compress to JPEG
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        
        return buffer.getvalue()
    
    @staticmethod
    def to_base64(image_bytes: bytes) -> str:
        """Convert image bytes to base64 string."""
        return base64.b64encode(image_bytes).decode('utf-8')
    
    @staticmethod
    def detect_slide_type(page: fitz.Page) -> str:
        """
        Detect if slide contains diagrams, code, etc.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            'code', 'diagram', or 'standard'
        """
        text = page.get_text().lower()
        image_count = len(page.get_images())
        
        # Check for code
        code_indicators = ['def ', 'class ', 'function', 'return', '```', 'import', 'void ', 'int main']
        if any(indicator in text for indicator in code_indicators):
            return 'code'
        
        # Check for diagrams
        diagram_indicators = ['figure', 'diagram', 'chart', 'graph', 'illustration']
        if image_count > 2 or any(indicator in text for indicator in diagram_indicators):
            return 'diagram'
        
        return 'standard'
    
    @staticmethod
    def has_complex_visuals(page: fitz.Page) -> bool:
        """
        Check if slide has complex visuals that warrant multimodal analysis.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            True if slide has diagrams, images, or visual complexity
        """
        # Check image count
        image_count = len(page.get_images())
        if image_count > 1:
            return True
        
        # Check for visual indicators in text
        text = page.get_text().lower()
        visual_keywords = ['figure', 'diagram', 'table', 'chart', 'graph', 'image', 'illustration']
        if any(keyword in text for keyword in visual_keywords):
            return True
        
        return False
