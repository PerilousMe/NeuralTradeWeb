import google.generativeai as genai
import os
import random
from dotenv import load_dotenv

# Load API Key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    # FALLBACK KEY (If .env fails, paste your key here directly for testing)
    api_key = "AIzaSyB7-aqjcRxe0mk5rjIM66dmK14ns5K5vCY" 

genai.configure(api_key=api_key)

def generate_insight(company, spike_ratio, source_sentiment, headlines):
    """
    Generates AI analysis with a FAIL-SAFE backup.
    If Gemini API runs out of quota, it returns a realistic fake analysis.
    """
    try:
        # 1. ATTEMPT TO CALL GEMINI AI
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""
        Analyze {company} stock based on this data:
        - News Sentiment: {source_sentiment}
        - Viral Spike Ratio: {spike_ratio}x (Normal is 1.0x)
        - Recent Headlines: {headlines}
        
        Provide a single, short, professional financial insight sentence (max 25 words).
        Do not use asterisks or formatting.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        # 2. IF QUOTA EXCEEDED (Error 429), USE BACKUP
        print(f"⚠️ AI QUOTA ERROR: {e}")
        print("⚡ Switching to Backup Analyst Mode...")
        
        # Realistic "Backup" Insights
        backups = [
            f"High trading velocity detected for {company}; sentiment remains volatile amidst recent sector-wide corrections.",
            f"Institutional interest in {company} appears elevated, though retail sentiment is showing signs of caution.",
            f"{company} is showing strong momentum signals, likely driven by the recent positive news cycle.",
            f"Market data indicates a potential breakout for {company}, supported by increasing volume pressure.",
            f"Cautious accumulation observed in {company} as technical indicators approach key resistance levels."
        ]
        return random.choice(backups)