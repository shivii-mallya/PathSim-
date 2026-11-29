# PathSim

PathSim is an AI-powered career simulation and adaptive learning roadmap platform for students.

> **Current Phase:** Project foundation and reusable AI helper (welcome screen + structured Gemini JSON helper with sample fallback).

## Project Structure

```text
.
├── app.py              # Streamlit entry point (welcome screen)
├── ai_helper.py        # Reusable Gemini structured JSON helper + validation + fallback
├── test_ai_helper.py   # Offline validation/fallback tests and optional live API check
├── requirements.txt    # Python dependencies
├── .env.example        # Template for environment variables
├── .gitignore          # Files excluded from Git (.env, .venv, __pycache__, local data)
└── README.md           # Setup and usage instructions
```

## Setup (Windows PowerShell)

1. **Create and activate a virtual environment**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks script activation, run this once in the current session:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**

   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy `.env.example` to `.env` and add your Gemini API key:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` and set `GEMINI_API_KEY=...`. If no valid API key is set, PathSim automatically uses clearly labelled sample/demo fallback results.

## Run the App

```powershell
streamlit run app.py
```

## Test the AI Helper

Run the test script to verify schema validation, error handling, and sample fallback behavior (plus a live Gemini check if `GEMINI_API_KEY` is configured):

```powershell
python test_ai_helper.py
```
