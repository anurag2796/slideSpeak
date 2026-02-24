# Architecture Overview

Slide Speak is designed with a modern, decoupled architecture, separating the core ML/processing engine from the interface layers.

## High-Level System Design

1. **Frontend**: A sleek React application (built with Vite and Tailwind CSS) handling user file uploads and status tracking.
2. **Backend**: A FastAPI server that handles file ingestion, session management, and triggers the core processing pipeline.
3. **Core Engine**: A Python-based hybrid pipeline that implements a fallback mechanism between lexical search and visual deep learning.

### The Hybrid Engine

The core innovation is the Hybrid Analysis Engine, which balances processing speed and annotation depth:
- **Fast Path (Text Alignment)**: Uses `scikit-learn`'s `TfidfVectorizer` and `cosine_similarity` to align transcript segments to slide texts extracted via `PyMuPDF`.
- **Deep Path (Vision Analysis)**: Integrates with `Ollama` running local multimodal LLMs (e.g., `llava:7b`). It sends the slide image and context to the LLM to generate descriptive annotations for complex visuals like charts or diagrams.

### Storage & Caching

- **File System**: `SessionManager` organizes assets into `backend/files/{session_id}/pdfs` and `.../transcripts`. 
- **Caching**: `MultimodalCache` uses `diskcache` to store LLM responses keyed by an MD5 hash of the slide image and the transcript prompt, dramatically improving speed on reruns.

### PDF Manipulation
- `PDFEngine` utilizes `PyMuPDF` (fitz) to extend the PDF canvas by a defined ratio (e.g., +40% width) and dynamically inject the generated contextual notes into the newly created margin.
