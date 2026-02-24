# Troubleshooting

Running Slide Speak locally can occasionally hit environmental edge-cases.

### Ollama Model Exceptions
**Error**: `❌ Ollama is not running` / `❌ Model {model} not found`.
**Fix**: Ensure the Ollama daemon is active. If your required visual parameter isn't downloaded, install it manually:
```bash
ollama pull llava:7b
```
*(The system gracefully falls back to text-only mode when disconnected).*

### Missing Slide Context / Empty Annotations
**Symptom**: Slides without text show poor/empty alignment.
**Fix**: Ensure that the `--mode hybrid` isn't inaccurately caching bad textual metrics. Try running the extraction manually via:
```bash
python backend/cli.py slides.pdf transcript.vtt --mode multimodal --force-multimodal
```

### PyMuPDF Encoding Crashes
**Error**: `fitz` fails to extend canvas on protected documents.
**Fix**: Ensure your source ingest PDFs are not password protected, or encrypted with strict permission models.

### React Dev Server Refusals
**Error**: Failed to fetch or API timeouts.
**Fix**: Ensure the backend mapping runs on `localhost:8000` so Vite proxy and default configurations point correctly to FastAPI endpoints.
