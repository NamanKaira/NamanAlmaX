import os #chatgpt
import logging
from pathlib import Path
from typing import Any, Dict

import requests
import streamlit as st
from dotenv import load_dotenv

from backend.ai_processor import format_for_webhook, process_document


# -------------------------------
# Logging Setup
# -------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    force=True,
)
logger = logging.getLogger(__name__)

load_dotenv()
st.set_page_config(page_title="AI Document Orchestrator", page_icon="🧠", layout="wide")


# -------------------------------
# Send to n8n Webhook
# -------------------------------
def send_to_n8n(payload: Dict[str, Any]) -> tuple[requests.Response | None, str | None]:
    webhook_url = os.getenv("N8N_WEBHOOK_URL")

    if not webhook_url:
        return None, "❌ N8N_WEBHOOK_URL is NOT set in .env"

    try:
        logger.info(f"Sending POST to n8n webhook: {webhook_url}")

        resp = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=20,
        )
        print(resp.text)

        logger.info(f"n8n responded: {resp.status_code} — {resp.text[:500]}")
        return resp, None

    except Exception as exc:
        logger.error(f"Failed to reach n8n webhook: {exc}")
        return None, f"❌ Could not reach n8n webhook: {exc}"


# -------------------------------
# MAIN STREAMLIT APP
# -------------------------------
def main():
    st.title("AI-Powered Document Orchestrator")
    st.markdown("Upload a document → analyze → send results to n8n webhook")

    # ---- Sidebar Info ----
    with st.sidebar:
        st.header("Configuration")
        st.write(f"N8N Webhook URL Set: {'✅' if os.getenv('N8N_WEBHOOK_URL') else '⚠️'}")
        st.write(f"Gemini API Key Set: {'✅' if os.getenv('GEMINI_API_KEY') else '⚠️'}")

    uploaded = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "doc", "txt"])

    if uploaded is None:
        st.info("Waiting for a document...")
        return

    # save locally
    temp_dir = Path("tmp_uploads")
    temp_dir.mkdir(exist_ok=True)
    file_path = temp_dir / uploaded.name
    file_path.write_bytes(uploaded.read())

    # -------------------------------
    # PROCESS DOCUMENT BUTTON
    # -------------------------------
    if st.button("Process Document", type="primary"):
        with st.spinner("Analyzing document with Gemini..."):
            result = process_document(file_path)

        st.subheader("AI Result")
        st.json(result)

        payload = format_for_webhook(result)

        st.session_state["payload"] = payload  # save payload for next button

        st.success("Document processed successfully!")
        st.caption("Webhook Payload:")
        st.json(payload)

    # -------------------------------
    # SEND TO N8N BUTTON
    # -------------------------------
    if "payload" in st.session_state:
        st.divider()
        st.subheader("Send to n8n Webhook")

        if st.button("Send to n8n Webhook", key="send_n8n"):
            payload = st.session_state["payload"]

            resp, error = send_to_n8n(payload)
            print(payload)

            if error:
                st.session_state["n8n_status"] = {"ok": False, "msg": error}
            elif resp and resp.ok:
                st.session_state["n8n_status"] = {
                    "ok": True,
                    "msg": f"✅ Successfully sent to n8n (Status {resp.status_code})",
                    "response": resp.text,
                }
            else:
                st.session_state["n8n_status"] = {
                    "ok": False,
                    "msg": f"❌ n8n responded with error status {resp.status_code}",
                    "response": resp.text if resp else "",
                }

    # -------------------------------
    # SHOW SEND RESULT (PERSISTENT)
    # -------------------------------
    if "n8n_status" in st.session_state:
        status = st.session_state["n8n_status"]

        st.divider()
        st.subheader("n8n Webhook Status")

        if status["ok"]:
            st.success(status["msg"])
        else:
            st.error(status["msg"])

        if "response" in status:
            st.caption("Response from n8n:")
            st.code(status["response"])


# Run App
if __name__ == "__main__":
    main()
