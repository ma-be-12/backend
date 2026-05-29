import os
import sys
import json
import requests
import random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add the directory of main.py to the search path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_brain import generate_daily_briefing, SUPABASE_URL, SUPABASE_KEY, GEMINI_API_KEY
import google.generativeai as genai
import uvicorn

app = FastAPI(
    title="Adama City Brain: AI Operations Backend",
    description="Python API engine connecting department operational logs to Gemini AI analysis.",
    version="1.0.0"
)

# Enable CORS (Allows the React/Next.js frontend to communicate with this backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TaskCreate(BaseModel):
    department_id: str
    task_description: str

class ComplaintCreate(BaseModel):
    title: str
    department_id: str
    description: str

class ChatMessage(BaseModel):
    message: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "Adama City Brain",
        "region": "Oromia, Ethiopia",
        "engine": "FastAPI + Gemini AI Core"
    }

@app.post("/briefing/generate")
def trigger_briefing():
    """
    Triggers the AI Brain logic:
    1. Fetches daily reports from Supabase REST API.
    2. Sends them to Google Gemini API.
    3. Saves the translated summaries (EN/AM) back to Supabase.
    """
    result = generate_daily_briefing()
    if not result:
        raise HTTPException(
            status_code=500, 
            detail="Failed to generate daily briefing. Check server console logs."
        )
    return {
        "status": "success",
        "message": "Daily executive briefing generated and synchronized successfully.",
        "data": result
    }

@app.get("/api/briefing/latest")
def get_latest_briefing():
    """Retrieves the newest AI executive summary."""
    try:
        if SUPABASE_URL and SUPABASE_KEY:
            url = f"{SUPABASE_URL}/rest/v1/executive_briefings"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}"
            }
            params = {
                "select": "content_en, content_am, briefing_date",
                "order": "created_at.desc",
                "limit": "1"
            }
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200 and response.json():
                return response.json()[0]
    except Exception as e:
        print(f"Database error: {e}")
    
    # Fallback if empty
    return {
        "content_en": "Revenue collection is up by 8% due to Geda digital taxation portal. Road rehabilitation on Bole Road is 78% complete. Water reservoir levels remain optimal at 82% capacity.",
        "content_am": "በገዳ ወረዳ በተጀመረው አዲስ ዲጂታል የግብር አሰባሰብ ምክንያት ገቢ በ8% ጨምሯል። የቦሌ መንገድ ጥገና 78% ደርሷል። የውሃ ማጠራቀሚያዎች በ82% አቅም በጥሩ ሁኔታ ላይ ይገኛሉ።",
        "briefing_date": "2026-05-29"
    }

@app.get("/api/departments")
def get_departments():
    """Retrieves live metrics for all departments."""
    try:
        if SUPABASE_URL and SUPABASE_KEY:
            url = f"{SUPABASE_URL}/rest/v1/departments"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}"
            }
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        print(f"Database error: {e}")
    
    # Fallback mock data matching front-end schema
    return [
        {"id": "infrastructure", "name": "Public Infrastructure", "status": "warning", "key_metric_value": "78%"},
        {"id": "health", "name": "Health Services", "status": "optimal", "key_metric_value": "88%"},
        {"id": "education", "name": "Education Services", "status": "stable", "key_metric_value": "96%"},
        {"id": "water", "name": "Water & Energy", "status": "stable", "key_metric_value": "79%"},
        {"id": "finance", "name": "Finance & Budget", "status": "optimal", "key_metric_value": "84%"}
    ]

@app.get("/api/anomalies")
def get_anomalies():
    """Retrieves active warning indicators or alerts."""
    return [
        {"title": "Asphalt delivery delays near Bole", "sector": "Sector 4", "severity": "medium"},
        {"title": "Water main pressure drop Kebele 04", "sector": "Kebele 04", "severity": "medium"},
        {"title": "Delayed school renovation Melka Adama", "sector": "Melka Adama", "severity": "low"}
    ]

@app.get("/api/stats")
def get_stats():
    """Returns general city dashboard metrics."""
    return {
        "population": "542,801",
        "budget": "ETB 4.2B",
        "active_projects": "1,248",
        "infrastructure_index": "42"
    }

@app.post("/api/tasks")
def create_task(task: TaskCreate):
    """Enables the Mayor to assign a new task to a department."""
    try:
        url = f"{SUPABASE_URL}/rest/v1/mayor_tasks"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        insert_data = {
            "department_id": task.department_id,
            "task_description": task.task_description,
            "status": "Pending"
        }
        response = requests.post(url, headers=headers, json=insert_data)
        if response.status_code in [200, 201]:
            return {"status": "success", "data": response.json()}
        raise HTTPException(status_code=response.status_code, detail=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/complaints")
def create_complaint(complaint: ComplaintCreate):
    """Logs a new citizen complaint."""
    try:
        import random
        random_num = random.randint(1000, 9999)
        comp_id = f"ADAMA-{random_num}-ETH"
        
        url = f"{SUPABASE_URL}/rest/v1/citizen_complaints"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        insert_data = {
            "id": comp_id,
            "title": complaint.title,
            "department_id": complaint.department_id,
            "description": complaint.description,
            "status": "Pending"
        }
        response = requests.post(url, headers=headers, json=insert_data)
        if response.status_code in [200, 201]:
            return {"status": "success", "id": comp_id, "data": response.json()}
        raise HTTPException(status_code=response.status_code, detail=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
def chat_with_brain(chat: ChatMessage):
    """
    Handles live chat queries from the Mayor:
    1. Fetches current database briefings and anomalies as context.
    2. Calls Gemini Generative AI (if configured).
    3. Returns live, context-aware responses (supports English/Amharic).
    """
    briefing_context = ""
    reports_context = ""
    
    # 1. Fetch data safely from Supabase (if keys exist)
    if SUPABASE_URL and SUPABASE_KEY and SUPABASE_URL != "None" and SUPABASE_KEY != "None":
        try:
            briefing_url = f"{SUPABASE_URL}/rest/v1/executive_briefings"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}"
            }
            params = {"select": "content_en", "order": "created_at.desc", "limit": "1"}
            briefing_res = requests.get(briefing_url, headers=headers, params=params)
            if briefing_res.status_code == 200 and briefing_res.json():
                briefing_context = briefing_res.json()[0].get("content_en", "")

            reports_url = f"{SUPABASE_URL}/rest/v1/department_reports"
            reports_res = requests.get(reports_url, headers=headers, params={"select": "title, details, department_id"})
            if reports_res.status_code == 200 and reports_res.json():
                reports_context = json.dumps(reports_res.json())
        except Exception as db_err:
            print(f"Database context query skipped: {db_err}")

    # 2. If Gemini API Key exists, use live AI processing
    if GEMINI_API_KEY and GEMINI_API_KEY != "None" and not GEMINI_API_KEY.startswith("AIzaSyyour"):
        try:
            system_instruction = (
                "You are the 'Adama City Brain AI Executive Assistant'. You are chatting directly with the Mayor of Adama.\n"
                "Answer the Mayor's questions clearly, helpfully, and professionally.\n\n"
                "Use the following real-time city data as context to answer accurately:\n"
                f"--- LATEST BRIEFING SUMMARY ---\n{briefing_context}\n\n"
                f"--- ACTIVE REPORT ENTRIES ---\n{reports_context}\n\n"
                "Guidelines:\n"
                "- If they ask in Amharic, reply in professional Amharic (አማርኛ).\n"
                "- If they ask in English, reply in English.\n"
                "- If they ask about specific metrics (like road completion, budget, leaks), use the details in the context above.\n"
                "- Keep your response clear and direct (under 3-4 sentences)."
            )

            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content([system_instruction, chat.message])
            return {"response": response.text.strip()}
        except Exception as gemini_err:
            print(f"Gemini API execution failed, falling back to smart router: {gemini_err}")

    # 3. Smart offline mock chatbot fallback (no keys needed)
    msg_lower = chat.message.lower()
    
    # Greetings
    if any(greet in msg_lower for greet in ["hello", "hi", "hey", "selam", "ሰላም"]):
        return {"response": "Greetings, Honorable Mayor. I am the Adama City Brain AI, your neural operational core. How can I assist you in managing the city sectors today?"}
    
    # City Status Check
    elif any(kw in msg_lower for kw in ["status", "how is the city", "operational index", "overview"]):
        return {"response": "Overall city systems are currently STABLE, Mayor. Public Infrastructure reports 1 warning (asphalt supply delay on Bole road), Water reservoirs are running at 82% capacity, and Geda district revenue sync has successfully completed."}
    
    # Water Sector
    elif "water" in msg_lower or "leak" in msg_lower or "pressure" in msg_lower:
        return {"response": "The Water department reports a pressure drop in Sector 4. Repairs are currently being handled by the emergency leak crew and are estimated to be completed in 2 hours."}
    
    # Finance Sector
    elif any(kw in msg_lower for kw in ["budget", "finance", "money", "revenue"]):
        return {"response": "Finance report: Current annual budget utilization stands at 84%. Revenue sync for Geda district tax digitization is complete, showing a positive 8% increase in collections."}
    
    # Infrastructure Sector
    elif any(kw in msg_lower for kw in ["road", "infrastructure", "asphalt", "construction"]):
        return {"response": "Infrastructure report: Bole Road rehabilitation is at 78%. We are experiencing asphalt delivery delays due to logistics bottlenecks at the regional hub, but expect them to clear tomorrow."}
    
    # Capabilities Question
    elif any(kw in msg_lower for kw in ["help", "what can you do", "features"]):
        return {"response": "I can synthesize daily department logs, compile executive briefings in English and Amharic, track citizen complaints in real time, and dispatch direct tasks to department heads."}
    
    # Dynamic random fallback for random questions
    else:
        fallbacks = [
            "Understood, Mayor. I have logged your query into the central archive. Current municipal grid operations remain within nominal parameters.",
            "Analyzing query... All main Adama city sectors (Finance, Health, Water) are reporting stable status. Let me know if I should dispatch specific directives.",
            "Understood. Sector operations are running stable. I am monitoring the active alerts for Bole Road and Sector 4 water pressure. Let me know if you need to dispatch emergency teams."
        ]
        return {"response": random.choice(fallbacks)}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    print(f"Adama City Brain API running on http://{host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=True)
