# API Reference

Slide Speak exposes a FastAPI application inside `backend/main.py`. The API enables standard RESTful communication for the React frontend.

## Endpoints

### 1. Create a Session
`POST /sessions`

**Request Body:**
```json
{
  "name": "Lecture 1"
}
```
**Response:**
```json
{
  "session_id": "uuid-string-here"
}
```

### 2. Upload Files
`POST /sessions/{session_id}/upload?type={pdf|transcript}`

- **Parameters:**
  - `session_id` (path): The UUID of the session.
  - `type` (query): Choose either `pdf` or `transcript`.
- **Body:** `multipart/form-data` with a file block.
- **Response:**
```json
{
  "filename": "lecture.pdf",
  "path": "backend/files/{session_id}/pdfs/lecture.pdf"
}
```

### 3. Process Session
`POST /sessions/{session_id}/process`

Triggers the transcription and slide alignment pipeline synchronously. 

**Response:**
```json
{
  "status": "completed",
  "output_files": [
    "backend/files/{session_id}/output/lecture_annotated.pdf"
  ]
}
```
*(Note: As of the MVP, this runs synchronously which may lead to timeouts on large PDFs. A background task version is planned.)*

### 4. Download Result
`GET /sessions/{session_id}/download/{filename}`

- **Response:** Returns the annotated PDF document as a `FileResponse`.

### 5. List Sessions
`GET /sessions`

- **Response:** Array of session_id strings available in the storage directory.
