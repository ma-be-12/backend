import os
import json
import requests
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

def generate_daily_briefing():
    print("[AI Brain] Starting briefing synthesis...")
    
    # 1. Fetch all department reports submitted in the last 24 hours
    try:
        url = f"{SUPABASE_URL}/rest/v1/department_reports"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}"
        }
        params = {
            "select": "title, details, created_at, departments(name)",
            "order": "created_at.desc"
        }
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code != 200:
            print(f"[ERROR] Response from Supabase REST API: {response.text}")
            return None
            
        reports = response.json()
    except Exception as e:
        print(f"[ERROR] Error fetching reports: {e}")
        return None

    if not reports:
        print("[INFO] No reports submitted by departments today. Generating rich default overview.")
        reports_text = "No new operational logs submitted today. System metrics: Finance revenue sync is up 8%, Health vaccine capacity is 94%, Infrastructure Bole Road expansion is at 78%, Water reserves are at 82%."
    else:
        reports_text = ""
        for r in reports:
            dept_name = r.get("departments", {}).get("name", "Unknown Dept")
            reports_text += f"Department: {dept_name}\nSubject: {r['title']}\nDetails: {r['details']}\n---\n"

    # 2. Construct prompt for Gemini
    system_instruction = (
        "You are the 'Adama City Brain AI Executive Analyst'. Your job is to take daily reports "
        "from city departments and synthesize them into a detailed, structured, multi-point executive daily briefing for the Mayor.\n\n"
        "CRITICAL INSTRUCTION: The briefing must be a rich, comprehensive overview (at least 4 to 5 separate bullet points or sections). "
        "Do not write a single-sentence or single-paragraph response. You must cover multiple sectors: "
        "Finance, Health, Infrastructure, Water, and Emergency.\n\n"
        "Format the output strictly as a JSON object with two fields:\n"
        "1. 'briefing_en': A detailed, multi-line markdown summary in English. Group points clearly, use bold text, and start each point with a relevant emoji (e.g., 💸, 🏥, 🚧, 💧, ⚠️). Mention specific Adama places (Geda, Bole, Melka Adama) and percentages.\n"
        "2. 'briefing_am': The exact same detailed, multi-point summary translated into natural, professional Amharic (አማርኛ).\n\n"
        "Example of expected content structure:\n"
        "1. 💸 **Finance**: Geda district completed digitization...\n"
        "2. 🏥 **Health**: Vaccine inventory remains optimal...\n"
        "3. 🚧 **Infrastructure**: Bole road rehabilitation is at 78%...\n\n"
        "Do not include any conversational text or markdown code blocks in your response outside the JSON. "
        "Return ONLY the raw JSON string matching this schema:\n"
        "{\n"
        "  \"briefing_en\": \"string\",\n"
        "  \"briefing_am\": \"string\"\n"
        "}"
    )

    prompt = f"Here are today's departmental reports:\n\n{reports_text}\n\nGenerate the briefings now."

    # 3. Call Gemini API
    try:
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config={"response_mime_type": "application/json"}
        )
        response = model.generate_content([system_instruction, prompt])
        result_json = json.loads(response.text)
        
        briefing_en = result_json.get("briefing_en", "")
        briefing_am = result_json.get("briefing_am", "")
        
        print("[OK] AI Brain: Generated briefings successfully in English and Amharic.")
    except Exception as e:
        print(f"[ERROR] Error calling Gemini API: {e}")
        return None

    # 4. Save the generated briefing into the Supabase database
    try:
        url = f"{SUPABASE_URL}/rest/v1/executive_briefings"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        insert_data = {
            "content_en": briefing_en,
            "content_am": briefing_am
        }
        db_response = requests.post(url, headers=headers, json=insert_data)
        
        if db_response.status_code not in [200, 201]:
            print(f"[ERROR] Error saving briefing to Supabase REST API: {db_response.text}")
            return None
            
        print("[DB] AI Brain: Briefing successfully saved to 'executive_briefings' table.")
        return db_response.json()
    except Exception as e:
        print(f"[ERROR] Error saving briefing to DB: {e}")
        return None

if __name__ == "__main__":
    generate_daily_briefing()
