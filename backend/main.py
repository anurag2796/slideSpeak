from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import shutil
from typing import List

from src.session_manager import SessionManager

app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_manager = SessionManager(storage_dir="backend/files")

class SessionCreate(BaseModel):
    name: str

@app.get("/")
def read_root():
    return {"message": "Slide Speak API"}

@app.post("/sessions")
def create_session(session: SessionCreate):
    session_id = session_manager.create_session(session.name)
    return {"session_id": session_id}

@app.get("/sessions")
def list_sessions():
    return session_manager.list_sessions()

@app.post("/sessions/{session_id}/upload")
async def upload_file(session_id: str, file: UploadFile = File(...), type: str = "pdf"):
    """
    type: 'pdf' or 'transcript'
    """
    if type not in ["pdf", "transcript"]:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    # Save temp
    try:
        # We need a seekable file for some operations, but shutil.copyfileobj works with Spooled
        saved_path = session_manager.save_file(session_id, file.file, file.filename, type)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    return {"filename": file.filename, "path": saved_path}

@app.post("/sessions/{session_id}/process")
async def process_session(session_id: str, background_tasks: BackgroundTasks):
    # Trigger processing in background
    # Note: For real progress tracking, we'd need a status store.
    # For now, client will just poll or wait (Wait finding out results not implemented yet)
    # Actually, let's just run sync for MVP or use background and simple status?
    # Let's run synchronously for now to keep it simple for the user response, 
    # unless it takes too long.
    
    try:
        output_files = session_manager.process_session(session_id)
        return {"status": "completed", "output_files": output_files}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions/{session_id}/download/{filename}")
def download_file(session_id: str, filename: str):
    file_path = os.path.join(session_manager.storage_dir, session_id, "output", filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
