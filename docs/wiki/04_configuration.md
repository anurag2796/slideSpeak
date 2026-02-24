# Configuration

Configuration logic bridges the CLI settings and core engines via `MultimodalConfig`.

## Deployment & Environments
- **CORS**: `main.py` currently allows `["*"]` cross-origin requests. *This must be locked down to the actual frontend host before production deployment.*
- **Storage Directory**: Default backend file storage is `backend/files`. Ensure this directory has proper read/write OS permissions.

## Hybrid Pipeline Configuration

When running through the CLI, `src/config.py` converts arguments into runtime settings:

| CLI Flag | Description | Default | Impact |
| --- | --- | --- | --- |
| `--model` | The local Ollama vision model | `llava:7b` | Determines inference quality and speed. |
| `--mode` | `text-only`, `multimodal`, `hybrid` | `hybrid` | Dictates if we use TF-IDF, forced LLM, or the confidence heuristic. |
| `--force-multimodal` | Boolean Flag | `False` | Bypasses the text confidence check entirely. |
| `--confidence-threshold` | Float (0 to 1.0) | `0.6` | In hybrid mode, if `cosine_similarity` < 0.6, triggers vision model. |
| `--ratio` | Float | `0.4` | The multiplier for margin creation. (e.g. 0.4 adds a 40% margin panel). |
| `--no-cache` | Boolean Flag | `False` | Disables `diskcache` reuse. |

## Integrating with Ollama
Make sure Ollama is accessible by the local backend environment. `ollama.chat()` runs natively targeting `localhost:11434`. If Ollama is hosted elsewhere, set the `OLLAMA_HOST` environment variable system-wide.
