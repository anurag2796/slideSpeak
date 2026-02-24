# Code Reference

This document provides a walk-through of the main classes and functions within the `backend/src/` directory.

## Core Components

### `MultimodalEngine` (`src/multimodal_engine.py`)
Handles all interactions with the local Vision LLM (Ollama).
- **`generate_notes_for_slide`**: Orchestrates slide rendering, cache checking, prompt generation, and the actual Ollama API call.
- **`should_use_multimodal`**: A heuristic function deciding if a slide warrants LLM analysis based on text alignment confidence and visual complexity.

### `ContentAligner` (`src/aligner.py`)
Responsible for the "Fast Path" text-to-text matching.
- **`extract_slide_text`**: Sweeps through a PDF and extracts text using `PyMuPDF`.
- **`align_transcript`**: Uses `TfidfVectorizer` to turn transcribed speech and slide text into vectors, then assigns speech segments to slides using `cosine_similarity`.

### `PDFEngine` (`src/pdf_engine.py`)
Handles all physical PDF manipulations.
- **`extend_canvas`**: Takes the original PDF, calculates a new width (e.g., adding 40%), creates a new document, and overlays the original page on the left.
- **`add_annotations`**: Receives an alignment dictionary and writes the summarized notes into the extended margin using `fitz.insert_textbox`.

### `SessionManager` (`src/session_manager.py`)
Manages the lifecycle of a processing job.
- **`process_session`**: The master orchestration function linking `TranscriptParser`, `SpeechCleaner`, `ContentAligner`, and `PDFEngine`. It concatenates inputs, applies timeline offsets for chunked transcripts, processes everything, and then splits the final annotated document back into its original parts.

### `SpeechCleaner` (`src/cleaner.py`) & `TranscriptParser` (`src/transcript_parser.py`)
- Parse raw `.vtt` and `.txt` files.
- `SpeechCleaner` removes filler words, deduplicates, and strips out timestamps where applicable for clearer contexts.
