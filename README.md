#🧠 AI Resume Analyzer & Automation Pipeline

An AI-powered resume screening system built using Google Gemini, Streamlit, and n8n automation.
This project automates resume analysis, experience-based filtering, and notification workflows through a scalable webhook-driven architecture.

🚀 Project Overview

Recruiters often spend significant time manually reviewing resumes.
This project solves that problem by providing an automated resume analysis and shortlisting pipeline that intelligently extracts key information from resumes and triggers automated workflows based on candidate experience.

The system analyzes uploaded resumes using Google Gemini, generates structured JSON output, and sends the results to an n8n webhook where conditional workflows automatically filter candidates and trigger email alerts.

🏗️ System Architecture

Upload → AI Processing → JSON Structuring → Webhook → Automation → Notification

Resume upload via Streamlit UI

AI-powered resume analysis using Google Gemini

Structured JSON generation

Webhook transfer to n8n

Experience-based filtering

Automated email notifications

✨ Features

AI-powered resume analysis using Google Gemini API

Supports PDF, DOCX, and TXT resume formats

Generates structured JSON outputs

Webhook-based automation integration with n8n

Experience-based candidate filtering

Automated email alerts

Error handling and logging

Deployed Streamlit application

🧠 Tech Stack
Layer	Technology
Frontend	Streamlit
AI Model	Google Gemini
Backend	Python
Automation	n8n
File Parsing	PyPDF2, python-docx
Integration	Webhooks
Deployment	Streamlit Cloud
🔁 Workflow

Upload resume

Click Process Document

AI analyzes resume and generates structured JSON

Click Send to n8n Webhook

n8n checks experience level

If experience > 2 years → email notification is triggered

🔐 Environment Variables

Create a .env file in the root directory:

GEMINI_API_KEY=your_gemini_api_key
N8N_WEBHOOK_URL=your_n8n_webhook_url

▶️ How to Run Locally
git clone https://github.com/yourusername/ai-resume-analyzer.git
cd ai-resume-analyzer
pip install -r requirements.txt
streamlit run app.py

📈 Future Enhancements

Skill scoring & role-based ranking

Resume database storage

HR dashboard & analytics

Multi-role filtering

Bulk resume upload

👤 Author

Naman Kaira
AI Automation / Data Science Enthusiast
