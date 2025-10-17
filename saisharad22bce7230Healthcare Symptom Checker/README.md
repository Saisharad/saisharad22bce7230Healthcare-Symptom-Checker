# Healthcare Symptom Checker (Educational)

Educational tool that accepts free-text symptoms and returns possible conditions and next-step recommendations using an LLM. Not medical advice.

## Features
- FastAPI backend (`/api/symptom-check`) with OpenAI LLM
- Optional SQLite history (`/api/history`) when enabled
- Minimal HTML frontend (`frontend/index.html`)
- Safety-first prompt and always-on disclaimer

## Quickstart

1. Create and activate a virtual environment
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Set environment variables (copy `.env.example` to `.env`)
- `OPENAI_API_KEY` (required)
- `MODEL_NAME` (default: `gpt-4o-mini`)
- `ENABLE_HISTORY` (true/false)
- `DATABASE_URL` (default sqlite aiosqlite)
- `CORS_ORIGINS` (comma-separated origins)

4. Run the API
```bash
uvicorn app.main:app --reload --port 8000
```

5. Open the demo frontend
- Open `frontend/index.html` in your browser, or
- Serve it with a simple static server and ensure CORS allows it.

## API

POST `/api/symptom-check`
```json
{
  "symptom_text": "Fever for 2 days, headache, muscle aches",
  "age": 32,
  "sex": "male"
}
```

Response
```json
{
  "disclaimer": "...",
  "conditions": [
    { "name": "Viral upper respiratory infection", "likelihood": "medium", "rationale": "..." }
  ],
  "recommendations": [
    { "action": "Hydration, rest", "urgency": "self-care" }
  ]
}
```

GET `/api/history?limit=20` (enabled only when `ENABLE_HISTORY=true`)

## Safety & Limitations
- This tool is for education only and not a substitute for professional medical advice, diagnosis, or treatment.
- The system avoids definitive diagnoses and highlights red flags when applicable.

## Demo Video
- Record a short screen capture showing: starting the API, entering symptoms via the frontend, and the response.

## License
MIT
