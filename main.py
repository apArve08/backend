from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json

load_dotenv(override=True)

app = FastAPI()

# Allow CORS for the frontend Next.js app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gemini configuration
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "your-api-key")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

from typing import Optional

class RunData(BaseModel):
    strava_json: Optional[dict] = None
    manual_data: Optional[dict] = None

class PlanRequest(BaseModel):
    target_vision: str
    fitness_level: str
    health_level: str

@app.post("/analyze-meal")
async def analyze_meal(file: UploadFile = File(...)):
    try:
        content = await file.read()
        
        prompt = (
            "Analyze this meal photo in a Malaysian context (e.g., recognize if it's nasi lemak, "
            "roti canai, teh tarik, chicken rice, etc.). Provide an estimated nutritional breakdown "
            "(calories, carbs, protein, fat) and running-recovery advice based on the food identified."
        )
        
        response = model.generate_content([
            prompt,
            {"mime_type": file.content_type, "data": content}
        ])
        
        return {"analysis": response.text}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-run")
async def analyze_run(data: RunData):
    try:
        run_json = json.dumps(data.strava_json) if data.strava_json else None
        manual = data.manual_data
        
        if run_json:
            prompt = (
                f"Analyze this Strava run data and provide AI-powered performance insights including "
                f"pace trends, fatigue detection, and training load. The data is:\n\n{run_json}"
            )
        elif manual:
            prompt = (
                f"Analyze this manual run data: Distance: {manual.get('distance_km')}km, Time: {manual.get('time_minutes')} minutes. "
                f"Calculated Pace: {manual.get('calculated_pace')}. "
                f"Run Type: {manual.get('type')}. Notes: {manual.get('notes')}. "
                f"Provide a brief (3-4 sentence) AI analysis in a conversational tone. "
                f"Evaluate the pace for this type of run, mention effort level, and give one tip for the next run."
            )
        else:
            raise ValueError("No run data provided")

        response = model.generate_content(prompt)
        
        return {"analysis": response.text}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-plan")
async def generate_plan(data: PlanRequest):
    try:
        prompt = (
            f"Act as an expert fitness and nutrition AI coach. "
            f"The user's target/vision is: {data.target_vision}. "
            f"Their current fitness level is: {data.fitness_level}. "
            f"Their current health level/status is: {data.health_level}. "
            f"Based on this, generate a personalized plan covering:\n"
            f"1. Suggested Fitness Activities\n"
            f"2. Meal Suggestions (with a Malaysian context if possible)\n"
            f"3. General Nutrition Info & Macros\n"
            f"Format it beautifully using Markdown."
        )
        response = model.generate_content(prompt)
        return {"plan": response.text}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health-summary")
async def health_summary():
    # In a real app, this would be computed from the user's database records (e.g. Supabase)
    return {
        "vo2_max_estimate": 48.5,
        "weekly_mileage": "45.2",
        "recovery_score": 85,
        "insights": "You are recovering well. Try adding more easy miles to build base endurance."
    }
