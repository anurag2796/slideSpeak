# Current Challenges & Known Limitations

As Slide Speak matures into a full-stack product, it encounters technical constraints across the repository.

### Known Bugs and TODOs
1. **Frontend-Backend Syncing**: 
    - `backend/main.py` natively maps `/sessions/{session_id}/process` synchronously. Large lecture datasets run the risk of client timeouts. **TODO:** Shift to BackgroundTasks or a Celery integration.
2. **CORS Restrictions**:
    - `main.py` explicitly leaves `allow_origins=["*"]` uncommented as a **TODO** for lockdown before production.

### Architectural Limitations
1. **Session Management State**: 
    - Tracking active processes and offsets relies exclusively on OS-level directory scaffolding (`backend/files`). There is no true relational database management mapping. 
2. **Temporal vs Semantic Alignment**: 
    - `ContentAligner` defaults purely to max-cosine-similarity matrixes. If a speaker verbally references a chart from *"Slide 3"* while visually presenting *"Slide 10"*, the script forcefully maps that dialogue block back to Slide 3, breaking chronological logic.
3. **Transcript Chunk Metadata**:
    - `.txt` document chunks inherently lack exact timecode limits. Mixing `.txt` and `.vtt` inputs creates brittle duration-offset arithmetic in the preprocessing phase.
