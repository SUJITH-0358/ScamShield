
# 🛡️ ScamShield – AI-Powered Scam Detection System

## About the Project
ScamShield is a Generative AI-based application designed to help users identify potentially fraudulent SMS messages, WhatsApp messages and emails.

It combines rule-based detection with Google Gemini AI to analyze suspicious messages and provide safety recommendations.

## Features
- AI-powered scam message analysis
- Rule-based risk scoring (0–100)
- High Risk, Suspicious and Low Risk categories
- Detection of suspicious links
- Explanation of detected scam indicators
- Analysis history
- Dashboard statistics
- Clear analysis history

## Technologies Used
- Python
- Streamlit
- Google Gemini AI
- Google GenAI SDK
- JSON

## How to Run

1. Install Python.
2. Install the required packages:
   `pip install streamlit google-genai`
3. Configure your Gemini API key in:
   `.streamlit/secrets.toml`

Example configuration:

    GEMINI_API_KEY = "YOUR_API_KEY"

4. Run the application:

    python -m streamlit run app.py

## Disclaimer
ScamShield is an educational prototype. Its risk scores are heuristic indicators and are not verified fraud probabilities. Always verify suspicious messages through official channels.

## Developer
Built as a Generative AI academic project.
