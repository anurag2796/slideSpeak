# Slide Speak Wiki

Welcome to the Slide Speak comprehensive documentation brain. Slide Speak is an advanced tool that synchronizes lecture transcripts with their corresponding slides, leveraging both text-based TF-IDF alignment and local Vision LLMs (via Ollama) to generate smart margin annotations.

## Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/slide_speak.git
cd slide_speak

# Install Backend dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start Backend API
python backend/main.py

# CLI Usage (Hybrid Mode)
python backend/cli.py data/lecture.pdf data/transcript.txt --mode hybrid --output annotated_lecture.pdf
```

## System State
Currently, the system features a robust Python/FastAPI backend and a React (Vite) frontend. The core logic supports purely text-based (fast) alignment as well as a multimodal hybrid mode that uses models like `llava:7b` to parse complex visual diagrams.

## Table of Contents
1. [Architecture Overview](01_architecture.md)
2. [Code Reference](02_code_reference.md)
3. [API Reference](03_api_reference.md)
4. [Configuration](04_configuration.md)
5. [Data Workflow](05_data_workflow.md)
6. [Current Challenges](06_current_challenges.md)
7. [Troubleshooting](07_troubleshooting.md)
8. [Project Journey](08_project_journey.md)
