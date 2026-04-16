# Job Recommendation System

This module delivers AI-powered job recommendations for candidates and AI-powered talent alerts for employers.

The active backend implementation is aligned with the `resume-shortlisting` module for AI, vector storage, and document parsing:

- `FastAPI`
- `Pydantic`
- `python-multipart`
- `ChromaDB`
- `FastEmbed`
- `pdfplumber`
- `python-docx`
- `LiteLLM`

This module also adds product-level features that do not exist in the smaller shortlisting service, including authentication, persistence, notifications, employer workflows, and frontend pages.

## Features

### Candidate Side

- Build a candidate profile from uploaded resume content, manual skills, preferred locations, salary expectations, experience level, and application history
- Generate ranked job recommendations with match percentage, match label, and one-line explanation
- Refresh recommendations daily or on demand
- Capture explicit feedback with `Interested` and `Not Interested`
- Show similar jobs on job detail pages
- Support opt-in email and push notifications for new matching jobs

### Employer Side

- Create jobs and automatically generate top candidate matches
- View ranked talent alerts with profile summaries and match scores
- Filter candidates by score, experience, location, and availability
- Sort talent alerts directly in the employer panel
- Trigger `Reach Out` actions from the recommendation panel

## Project Structure

```text
job_recommendation_system/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   └── requirements.txt
├── frontend/
│   ├── public/
│   └── src/
└── README.md
```

## Backend Tech Stack

- API: `FastAPI`
- Validation: `Pydantic`
- Database ORM: `SQLAlchemy`
- Auth: `python-jose`, `passlib`
- Embeddings: `FastEmbed`
- Vector store: `ChromaDB`
- Resume parsing: `pdfplumber`, `python-docx`
- Optional LLM integration package: `LiteLLM`

## Frontend Tech Stack

- `React`
- `react-router-dom`
- `react-scripts`

## Requirements

- Python `3.11`
- Node.js with `npm`

Python `3.14` is not recommended for this backend because some AI/vector dependencies may fail to build on Windows.

## Backend Setup

From the `backend` directory:

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Recommended Windows Setup

Use `.\venv\Scripts\python.exe` explicitly instead of plain `python`.

If install fails because of Windows long-path issues, use a short mapped drive:

```powershell
subst X: D:\job_recommendation_system\job_recommendation_system\backend
cd X:\
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend default URL:

- `http://127.0.0.1:8000`

## Frontend Setup

From the `frontend` directory:

```powershell
npm install
npm start
```

Frontend default URL:

- `http://localhost:3000`

## Running Both

Use two terminals.

Terminal 1:

```powershell
cd D:\job_recommendation_system\job_recommendation_system\backend
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Terminal 2:

```powershell
cd D:\job_recommendation_system\job_recommendation_system\frontend
npm install
npm start
```

## Current Recommendation Flow

1. Candidate profile data is collected from profile form inputs and uploaded resume content.
2. Candidate profile text is embedded with `FastEmbed`.
3. Candidate embeddings are stored in `ChromaDB`.
4. Job descriptions are embedded with `FastEmbed`.
5. Job embeddings are stored in `ChromaDB`.
6. Candidate-job similarity is combined with skill overlap, location fit, salary fit, experience alignment, application history, and feedback adjustments.
7. Recommendations and employer talent alerts are ranked by the final blended score.

## ChromaDB Storage

- Candidate embeddings are stored in the `candidate_profiles` collection
- Job embeddings are stored in the `job_profiles` collection
- Existing legacy vector rows are lazily reindexed into Chroma the next time they are scored
- Chroma data is persisted locally through backend configuration

## Troubleshooting

### Wrong Python Version

Check the interpreter directly:

```powershell
.\venv\Scripts\python.exe -V
```

Use Python `3.11` for backend installs.

### Windows Long Path Error

If packages such as `litellm`, `chromadb`, or `fastembed` fail to install, use a short mapped drive such as `X:\` and recreate the virtual environment from that path.

### Locked Virtual Environment

If Windows refuses to delete `venv`, stop running Python processes first:

```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Remove-Item -Recurse -Force .\venv
```

### Chroma Embedding Runtime Error

If recommendation requests fail after startup, restart the backend after pulling the latest code so the patched Chroma embedding fetch logic is loaded.

## Notes

- Candidate login and employer login are supported separately
- Resume upload supports `PDF`, `DOCX`, and plain text files
- The module keeps recommendation snapshots for daily refresh behavior
- Chroma collections are stored locally through backend configuration
- The active recommendation engine is `backend/app/services/recommendation_v2.py`

## Status

This module is set up as the job recommendation and talent alert companion to the `resume-shortlisting` module and now uses the same AI/vector/document-processing stack on the backend.
