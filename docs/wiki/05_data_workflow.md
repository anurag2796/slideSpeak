# Data Workflow

The following outlines the data progression from file upload to final annotated artifact.

## 1. Data Ingestion
Users interact through either the terminal interface (`cli.py`) or the FastAPI endpoints (via React frontend). Uploaded files are categorized into `/pdfs` and `/transcripts` inside a UUID-stamped session folder (managed by `SessionManager`).

## 2. Preprocessing
- **PDFs**: If multiple PDFs are present, they are merged sequentially.
- **Transcripts**: `.vtt` and `.txt` files are concatenated. The `TranscriptParser` decodes timestamp blocks while the `SpeechCleaner` normalizes the copy by removing standard dictation filler words ("um", "uh") and calculating correct timecode offsets relative to prior segments.

## 3. The Hybrid Loop
Slide content is scanned by `ContentAligner` to extract explicit textual data:
- Vectorization builds a matrix out of Slide Texts and the Transcript corpus. 
- A simple heuristic identifies text confidence levels per slide.
- **Branch A (Text Only)**: Slide simply inherits the max cosine similarity speech segment.
- **Branch B (Multimodal)**: Slide is rasterized to a JPG/PNG context and fed alongside the transcript chunk into the local `Ollama` model (`llava:7b`) to generate a specialized visual summarization context. 

## 4. PDF Output Construction 
`PDFEngine` builds the final artifact:
- A new PDF replaces the old canvas with a wider bounding box (defined by `ratio`).
- The original slide fits to the left canvas.
- Summarized notes and verbatim segments are dynamically styled via PyMuPDF string rendering on the newly created right margin.
- The user downloads or routes the new `.pdf` from the API or output stream.
