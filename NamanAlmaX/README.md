# AI-Powered Document Orchestrator

Streamlit front end + Gemini-powered backend + n8n webhook to automate email flows based on document analysis.

## Quickstart
- Python 3.10+ recommended.
- Install deps: `pip install -r requirements.txt`
- Copy `.env.example` to `.env` and set your keys:
  - `GEMINI_API_KEY`
  - `N8N_WEBHOOK_URL` (your n8n webhook endpoint)
- Run locally: `streamlit run app.py`

## Project layout
```
app.py                  # Streamlit UI
backend/ai_processor.py # Gemini processing & document ingestion
.env.example            # Env variable template
requirements.txt        # Python deps
```

## Workflow
1) User uploads PDF/DOCX/TXT in Streamlit.
2) `ai_processor` extracts text and calls Gemini for summary, category, risk flags.
3) User can push the structured result to n8n via webhook.
4) n8n applies rules (e.g., high risk → email admin) and sends emails.

## n8n webhook payload
```json
{
  "summary": "...",
  "category": "Invoice|Contract|Proposal|Report|Other",
  "risk_level": "LOW|MEDIUM|HIGH",
  "keywords": ["..."],
  "missing_fields": false,
  "rationale": "...",
  "raw_excerpt": "first 500 chars"
}
```

## Notes
- The app degrades gracefully when `GEMINI_API_KEY` is missing (returns placeholder analysis).
- Adjust `MAX_CHARS` and `MODEL_NAME` in `backend/ai_processor.py` as needed (default: `gemini-1.5-flash`).
- Get your Gemini API key from: https://aistudio.google.com/apikey
- For production, add auth, storage (S3/Drive), and HTTPS for the webhook.


