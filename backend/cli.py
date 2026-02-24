import argparse
import os
import fitz
from src.pdf_engine import PDFEngine
from src.transcript_parser import TranscriptParser
from src.cleaner import SpeechCleaner
from src.aligner import ContentAligner
from src.config import MultimodalConfig
from src.multimodal_engine import MultimodalEngine
from src.utils.health_check import OllamaHealthCheck
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

console = Console()

def add_multimodal_args(parser):
    """Add multimodal-specific arguments."""
    
    mm_group = parser.add_argument_group('Multimodal Options')
    
    mm_group.add_argument(
        '--multimodal',
        action='store_true',
        help='Enable multimodal processing (requires Ollama)'
    )
    
    mm_group.add_argument(
        '--model',
        type=str,
        default='llava:7b',
        help='Multimodal model to use (default: llava:7b)'
    )
    
    mm_group.add_argument(
        '--mode',
        choices=['text-only', 'multimodal', 'hybrid'],
        default='hybrid',
        help='Processing mode (default: hybrid)'
    )
    
    mm_group.add_argument(
        '--force-multimodal',
        action='store_true',
        help='Force multimodal for all slides (ignores confidence threshold)'
    )
    
    mm_group.add_argument(
        '--no-cache',
        action='store_true',
        help='Disable caching'
    )
    
    mm_group.add_argument(
        '--confidence-threshold',
        type=float,
        default=0.6,
        help='Confidence threshold for hybrid mode (default: 0.6)'
    )

def process_text_only(args):
    """Original text-only processing pipeline."""
    
    console.print("[cyan]--- Slide Speak Pipeline Started (Text-Only Mode) ---[/cyan]")
    
    # 1. Parse Transcript
    console.print("Parsing transcript...")
    parser_obj = TranscriptParser()
    
    # Auto-detect file type
    if args.transcript_path.endswith('.txt'):
        segments = parser_obj.parse_txt(args.transcript_path)
    else:
        segments = parser_obj.parse_vtt(args.transcript_path)
        
    console.print(f"Parsed {len(segments)} segments.")

    # 2. Clean Speech
    console.print("Cleaning speech...")
    cleaner = SpeechCleaner()
    cleaned_segments = cleaner.clean_segments(segments)
    
    # 3. Extract Slide Text & Align
    console.print("Aligning content...")
    aligner = ContentAligner()
    slide_texts = aligner.extract_slide_text(args.pdf_path)
    if not slide_texts:
         console.print("[yellow]Warning: No text found in PDF. Alignment might fail.[/yellow]")
    
    alignment = aligner.align_transcript(cleaned_segments, slide_texts)
    console.print(f"Aligned content to {len(alignment)} slides.")

    # 4. Process PDF
    console.print("Generating output PDF...")
    pdf_engine = PDFEngine()
    
    # Extend canvas
    temp_extended_path = args.output.replace(".pdf", "_temp.pdf")
    pdf_engine.extend_canvas(args.pdf_path, temp_extended_path, ratio=args.ratio)
    
    # Add annotations
    pdf_engine.add_annotations(temp_extended_path, alignment, match_output_path=args.output)
    
    # Cleanup
    if os.path.exists(temp_extended_path):
        os.remove(temp_extended_path)

    console.print(f"[bold green]✅ Success! Output saved to {args.output}[/bold green]")

def process_multimodal(args):
    """Multimodal processing pipeline."""
    
    # Health check
    if not OllamaHealthCheck.is_available():
        console.print("[bold red]❌ Ollama is not running[/bold red]")
        OllamaHealthCheck.suggest_setup(args.model)
        console.print("[yellow]Falling back to text-only mode...[/yellow]")
        process_text_only(args)
        return
    
    if not OllamaHealthCheck.model_exists(args.model):
        console.print(f"[bold red]❌ Model {args.model} not found[/bold red]")
        console.print(f"[yellow]Run: ollama pull {args.model}[/yellow]")
        console.print("\n[yellow]Falling back to text-only mode...[/yellow]")
        process_text_only(args)
        return
    
    console.print(f"[bold cyan]--- Slide Speak Pipeline Started (Multimodal Mode) ---[/bold cyan]")
    console.print(f"[dim]Using model: {args.model}[/dim]")
    
    # Create config
    config = MultimodalConfig.from_args(args)
    
    # Load PDF
    console.print(f"[cyan]Loading PDF: {args.pdf_path}[/cyan]")
    doc = fitz.open(args.pdf_path)
    
    # Parse and clean transcript
    console.print("Parsing transcript...")
    parser_obj = TranscriptParser()
    
    # Auto-detect file type
    if args.transcript_path.endswith('.txt'):
        segments = parser_obj.parse_txt(args.transcript_path)
    else:
        segments = parser_obj.parse_vtt(args.transcript_path)
    
    cleaner = SpeechCleaner()
    cleaned_segments = cleaner.clean_segments(segments)
    
    # Align transcript to slides (text-based)
    console.print("Aligning transcript to slides...")
    aligner = ContentAligner()
    slide_texts = aligner.extract_slide_text(args.pdf_path)
    text_alignment = aligner.align_transcript(cleaned_segments, slide_texts)
    
    # Initialize multimodal engine
    engine = MultimodalEngine(config)
    
    # Process slides
    console.print(f"\n[bold green]Processing {len(doc)} slides with {config.mode} mode[/bold green]")
    
    annotations = {}
    multimodal_count = 0
    text_only_count = 0
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        
        task = progress.add_task("Processing...", total=len(doc))
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            transcript_text = text_alignment.get(page_num, "")
            
            # Decide whether to use multimodal
            if config.mode == 'text-only':
                use_multimodal = False
            elif config.mode == 'multimodal' or config.force_multimodal:
                use_multimodal = True
            else:  # hybrid mode
                # Simple confidence heuristic
                text_confidence = 0.8 if transcript_text else 0.3
                use_multimodal = engine.should_use_multimodal(page, text_confidence, config)
            
            if use_multimodal:
                progress.update(task, description=f"[green]Slide {page_num+1}: Multimodal")
                result = engine.generate_notes_for_slide(
                    page=page,
                    transcript_text=transcript_text,
                    page_num=page_num+1,
                    total_pages=len(doc)
                )
                annotation = f"{result['summary']}\n\n📌 {result['annotation']}"
                multimodal_count += 1
            else:
                progress.update(task, description=f"[blue]Slide {page_num+1}: Text-only")
                annotation = transcript_text
                text_only_count += 1
            
            annotations[page_num] = annotation
            progress.advance(task)
    
    # Show processing summary
    console.print(f"\n[dim]Processed {multimodal_count} slides with multimodal, {text_only_count} with text-only[/dim]")
    
    # Generate output PDF
    console.print("[cyan]Generating annotated PDF...[/cyan]")
    pdf_engine = PDFEngine()
    
    # Extend canvas
    temp_extended_path = args.output.replace(".pdf", "_temp.pdf")
    pdf_engine.extend_canvas(args.pdf_path, temp_extended_path, ratio=config.margin_ratio)
    
    # Add annotations
    pdf_engine.add_annotations(temp_extended_path, annotations, match_output_path=args.output)
    
    # Cleanup
    if os.path.exists(temp_extended_path):
        os.remove(temp_extended_path)
    
    doc.close()
    
    console.print(f"[bold green]✅ Success! Output saved to {args.output}[/bold green]")
    
    # Show cache stats if enabled
    if config.cache_enabled and engine.cache:
        stats = engine.cache.stats()
        console.print(f"[dim]Cache: {stats['size']} entries, {stats['volume_mb']:.1f}MB[/dim]")

def main():
    parser = argparse.ArgumentParser(description="Slide Speak: Synchronize transcripts with lecture slides.")
    parser.add_argument("pdf_path", help="Path to the original lecture slides PDF")
    parser.add_argument("transcript_path", help="Path to the transcript file (.vtt or .txt)")
    parser.add_argument("--output", "-o", default="output_slides.pdf", help="Path for the output PDF")
    parser.add_argument("--ratio", "-r", type=float, default=0.4, help="Ratio to extend the PDF canvas (default: 0.4)")
    
    add_multimodal_args(parser)
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.pdf_path):
        console.print(f"[bold red]Error: PDF file not found at {args.pdf_path}[/bold red]")
        return
    if not os.path.exists(args.transcript_path):
        console.print(f"[bold red]Error: Transcript file not found at {args.transcript_path}[/bold red]")
        return
    
    # Choose processing mode
    if args.multimodal or args.mode != 'text-only':
        process_multimodal(args)
    else:
        process_text_only(args)

if __name__ == "__main__":
    main()
