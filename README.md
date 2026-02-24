# Slide Speak 🎙️📄

Slide Speak is a tool designed to synchronize lecture transcripts with their corresponding slides. It uses advanced NLP and optional local multimodal AI to align transcript text and generate smart annotations, creating a new PDF with extended margins for easier review.

## Features

- **Multimodal AI Analysis** (New!): Integrates local Vision LLMs (e.g., LLaVA via Ollama) to "read" slide diagrams and generate context-aware summaries.
- **Hybrid Processing**: Intelligently switches between fast text alignment and deep visual analysis based on slide complexity.
- **Slide-Transcript Alignment**: Automatically aligns transcript text segments to the most relevant slide using TF-IDF and Cosine Similarity.
- **Visual Annotation**: Extends the canvas of the original PDF and places annotations in the margins.
- **Dual Interface**:
    - **CLI**: Robust command-line interface for batch processing with advanced controls.
    - **Web API & Frontend**: (In development) FastAPI backend and React frontend.

## Detailed Execution Flow 🔄

The system follows a rigorous 4-step processing pipeline, leveraging specific technologies at each stage:

### 1. Ingestion Phase 📥
**Goal**: Convert raw files into processable data structures.
- **PDF Processing**: 
  - **Technology**: `PyMuPDF` (aka `fitz`).
  - **Technique**: Renders each PDF page into a high-resolution image (1024px width, JPEG quality 85) to serve as visual input for the vision model.
- **Transcript Processing**:
  - **Technology**: `webvtt-py` (for .vtt) or custom parsing (for .txt).
  - **Technique**: **Regex-based cleaning** removes timestamps, distinctive filler words (e.g., "um", "uh"), and merges fragmented lines into coherent speech segments.

### 2. Hybrid Analysis Engine 🧠
**Goal**: Intelligent routing to balance speed (text) and depth (vision).

1.  **Slide Classification (Heuristic)**:
    - **Technique**: Scans slide for visual markers (images, charts) and keyword density (e.g., "Figure", "Table") using `PyMuPDF`.
    - **Outcome**: Flags slide as `Visual` or `Text-Heavy`.

2.  **Text Alignment (The "Fast Path")**:
    - **Technology**: `scikit-learn` (`TfidfVectorizer`, `cosine_similarity`).
    - **Technique**: Converts both slide text and transcript segments into TF-IDF vectors. Calculates **Cosine Similarity** to find the best matching transcript segment for each slide.
    - **Threshold**: If confidence score < 0.6, it falls back to the vision model.

3.  **Vision Analysis (The "Deep Path")**:
    - **Technology**: `Ollama` (running local LLMs like `LLaVA` or `BakLLaVA`).
    - **Technique**: **Visual Question Answering (VQA)**. The system sends the slide image + aligned transcript to the model with a structured prompt (e.g., *"Analyze this diagram and explain its relation to the transcript"*).
    - **Optimization**: **Disk Caching** (`diskcache`) stores model responses based on a hash of the image and prompt, ensuring instant reruns.

### 3. Annotation Phase ✍️
**Goal**: Generate the final study aid.
- **Canvas Extension**:
    - **Technology**: `PyMuPDF`.
    - **Technique**: Creates a new PDF page with extended width (default `+40%` ratio). Places the original slide on the left.
- **Dynamic Typesetting**:
    - **Technique**: Calculates available margin space and dynamically wraps text. It renders the **AI-generated summary** (if available) followed by the **verbatim transcript segment**.

### 4. Output Generation 📤
- **Validation**: Ensures all pages are processed and annotations are within bounds.
- **Progress Tracking**: Uses `rich` library for real-time terminal visualization (spinners, progress bars).
- **Result**: Saves the final `.pdf` file to the specified output path.

## Installation

### 1. Common Setup
1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/slide_speak.git
    cd slide_speak
    ```
2.  **Install Python Dependencies**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ```

### 2. Multimodal Setup (Optional but Recommended)
For visual analysis features, you need [Ollama](https://ollama.com/) installed locally.

1.  **Install Ollama**: Follow instructions at [ollama.com](https://ollama.com).
2.  **Pull a Vision Model**:
    ```bash
    ollama pull llava:7b
    ```
    *Other compatible models: `llava-phi3` (faster), `llava:13b` (higher quality).*

## Usage

### standard Text-Only Processing
Fast alignment based on text similarity. Best for text-heavy slides.

```bash
python backend/cli.py data/lecture.pdf data/transcript.vtt --output text_only.pdf
```

### Multimodal Processing (Hybrid Mode)
The recommended default. Automatically uses vision model for complex slides (diagrams, images) and text alignment for simple slides.

```bash
python backend/cli.py data/lecture.pdf data/transcript.txt \
  --mode hybrid \
  --output annotated_lecture.pdf
```

### Advanced CLI Options

| Flag | Description | Default |
|------|-------------|---------|
| `--mode` | Processing mode: `hybrid`, `multimodal`, or `text-only` | `hybrid` |
| `--model` | Ollama model to use for vision analysis | `llava:7b` |
| `--ratio` | Canvas extension ratio (margin size) | `0.4` |
| `--force-multimodal` | Force vision analysis on EVERY slide | `False` |
| `--no-cache` | Disable disk caching of model responses | `False` |

**Example**:
```bash
python backend/cli.py slides.pdf transcript.txt \
  --mode multimodal \
  --model llava:13b \
  --ratio 0.5
```

## Project Structure

- `backend/`
    - `src/multimodal_engine.py`: Core logic for vision model interaction.
    - `src/aligner.py`: Text-based alignment logic.
    - `src/pdf_engine.py`: PDF manipulation and annotation.
    - `cli.py`: Main entry point.
- `data/`: Sample files.

## Future Plans

- **Improved Embeddings**: Switch to `sentence-transformers` for better text matching.
- **Interactive Q&A**: Chat with your slides using the local RAG pipeline.
- **Web Interface**: Complete the integration with the React frontend.
