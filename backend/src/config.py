"""Configuration for multimodal PDF processing."""

from dataclasses import dataclass
from typing import Literal


@dataclass
class MultimodalConfig:
    """Configuration for multimodal processing."""
    
    # Model settings
    model: str = "llava:7b"
    temperature: float = 0.3
    
    # Processing mode
    mode: Literal['text-only', 'multimodal', 'hybrid'] = 'hybrid'
    confidence_threshold: float = 0.6  # For hybrid mode
    force_multimodal: bool = False
    
    # Performance
    cache_enabled: bool = True
    cache_dir: str = '.cache/multimodal'
    
    # Image preprocessing
    max_image_dimension: int = 1024
    image_quality: int = 85
    
    # Output
    margin_ratio: float = 0.4
    annotation_max_words: int = 10
    note_max_sentences: int = 3
    
    @classmethod
    def from_args(cls, args):
        """Create config from CLI arguments."""
        return cls(
            model=getattr(args, 'model', 'llava:7b'),
            mode=getattr(args, 'mode', 'hybrid'),
            force_multimodal=getattr(args, 'force_multimodal', False),
            cache_enabled=not getattr(args, 'no_cache', False),
            margin_ratio=getattr(args, 'ratio', 0.4),
            confidence_threshold=getattr(args, 'confidence_threshold', 0.6)
        )
