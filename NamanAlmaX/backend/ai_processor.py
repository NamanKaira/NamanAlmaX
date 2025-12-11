import os
import json
import re
from pathlib import Path
from typing import Any, Dict

import google.generativeai as genai
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docx import Document

# Load environment variables once
load_dotenv()

MAX_CHARS = 8000  # avoid sending very large docs; tune as needed
MODEL_NAME = "gemini-2.5-flash"


def _ensure_client():
    """Configure Gemini client if API key exists."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name=MODEL_NAME)


def _read_text_from_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _read_text_from_docx(file_path: Path) -> str:
    doc = Document(str(file_path))
    return "\n".join([p.text for p in doc.paragraphs])


def _read_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return _read_text_from_pdf(file_path)
    if suffix in (".docx", ".doc"):
        return _read_text_from_docx(file_path)
    # Fallback for txt or other plain text
    return file_path.read_text(encoding="utf-8", errors="ignore")


def _sum_experience_years(text: str) -> float:
    """
    Heuristic: sum durations mentioned near an 'experience' section.
    Counts years directly and converts months to years.
    """
    lowered = text.lower()
    start_idx = lowered.find("experience")
    window = lowered[start_idx:] if start_idx != -1 else lowered

    year_matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?|yr\b)", window)
    month_matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:months?|mos?\b|mo\b)", window)

    years_total = sum(float(val) for val in year_matches)
    years_total += sum(float(val) / 12 for val in month_matches)
    return years_total


def process_document(file_path: Path) -> Dict[str, Any]:
    """
    Read the document, call Gemini for analysis, and return structured output.
    """
    raw_text = _read_text(file_path).strip()
    trimmed_text = raw_text[:MAX_CHARS]

    client = _ensure_client()
    if not client:
        # Graceful fallback to allow UI flow without a key
        return {
            "summary": "Gemini API key missing. Set GEMINI_API_KEY to enable AI.",
            "category": "unknown",
            "risk_level": "UNKNOWN",
            "keywords": [],
            "missing_fields": False,
            "rationale": "",
            "raw_excerpt": trimmed_text[:500],
        }

    prompt = (
        "You are an assistant that reviews business documents. "
        "Return ONLY valid JSON with these exact keys: summary (string, <=100 words), "
        "category (one of: Invoice|Contract|Proposal|Report|Other), "
        "risk_level (one of: LOW|MEDIUM|HIGH), "
        "keywords (array of up to 8 strings), "
        "missing_fields (boolean), "
        "rationale (string, short sentence). "
        "Analyze the following document content:\n\n"
        f"{trimmed_text}"
    )

    try:
        response = client.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "temperature": 0.3},
        )
        ai_text = (response.text or "").strip()
        
        # Parse JSON response
        try:
            parsed = json.loads(ai_text)
            experience_years = _sum_experience_years(trimmed_text)
            computed_risk = "HIGH" if experience_years > 2 else "LOW"

            rationale = parsed.get("rationale", "")
            computed_note = f"Risk set by experience total of ~{experience_years:.2f} years."
            rationale = f"{rationale} {computed_note}".strip()

            return {
                "summary": parsed.get("summary", ai_text),
                "category": parsed.get("category", "unknown"),
                "risk_level": computed_risk,
                "keywords": parsed.get("keywords", []),
                "missing_fields": parsed.get("missing_fields", False),
                "rationale": rationale,
                "raw_excerpt": trimmed_text[:500],
            }
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            experience_years = _sum_experience_years(trimmed_text)
            computed_risk = "HIGH" if experience_years > 2 else "LOW"

            return {
                "summary": ai_text,
                "category": "unknown",
                "risk_level": computed_risk,
                "keywords": [],
                "missing_fields": False,
                "rationale": f"Risk set by experience total of ~{experience_years:.2f} years.",
                "raw_excerpt": trimmed_text[:500],
            }
    except Exception as e:
        return {
            "summary": f"Error processing document: {str(e)}",
            "category": "unknown",
            "risk_level": "UNKNOWN",  # leave unknown on hard failure
            "keywords": [],
            "missing_fields": False,
            "rationale": "",
            "raw_excerpt": trimmed_text[:500],
        }


def format_for_webhook(result: Dict[str, Any]) -> Dict[str, Any]:
    """Return payload structure expected by n8n."""
    return {
        "summary": result.get("summary"),
        "category": result.get("category"),
        "risk_level": result.get("risk_level"),
        "keywords": result.get("keywords"),
        "missing_fields": result.get("missing_fields"),
        "rationale": result.get("rationale", ""),
        "raw_excerpt": result.get("raw_excerpt"),
    }


