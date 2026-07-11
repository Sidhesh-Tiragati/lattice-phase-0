 🚨  Situation Summary & Categorizer (Phase 0)

An asynchronous FastAPI web service designed to ingest messy, unformatted server room logs or employee status reports, process them locally via an LLM (Llama 3.2), and output pristine, categorized JSON payloads. The pipeline uses strict Pydantic v2 typed validation rules to lock down severities and classification groups.

⚙️ How to Boot and Test

1. Start your local model inside your command line prompt:
   ->Powershell
   ollama run llama3.2

2. Activate your project sandbox environment:
    ->PowerShell

   ./venv/Scripts/Activate.ps1
    pip install -r requirements.txt

3. Spin up the server tracking engine:
    ->PowerShell

    uvicorn study:app --reload

    Head to http://127.0.0.1:8000/docs and open the POST /process-report testing box and input your sitrep.
