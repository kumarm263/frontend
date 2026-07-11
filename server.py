import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Warning: GEMINI_API_KEY not found in environment variables.")

genai.configure(api_key=api_key)

# Generation config
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}

# Knowledge Base (Simplified from main.py)
# In a real app, we might import this or load from a shared JSON
KNOWLEDGE_CONTEXT = """
You are EcoVision's AI Farming Assistant. Your goal is to help farmers with crop diseases, fertilizers, irrigation, and pest control.
Use the following specific knowledge about likely crop issues if relevant:

CORN:
- Gray Leaf Spot: Rotate crops, use resistant hybrids.
- Common Rust: Plant resistant hybrids, use potassium nitrate.
- Northern Leaf Blight: Use resistant varieties, manage residue.

POTATO:
- Early Blight: Rotate crops, apply chlorothalonil/mancozeb.
- Late Blight: EMERGENCY. Destroy infected haulms, apply metalaxyl.

TOMATO:
- Bacterial Spot: Copper bactericides. Avoid overhead irrigation.
- Early Blight: Stake/prune plants, mulch soil.
- Late Blight: Highly destructive. Remove plants.
- Yellow Leaf Curl Virus: Control whiteflies.
- Mosaic Virus: Disinfect tools, wash hands (milk destroys virus).

RICE:
- Bacterial Leaf Blight: Reduce urea, apply potash/zinc.
- Blast: Flood field, tricyclazole.
- Brown Spot: Improve soil fertility.

SUGARCANE:
- Red Rot: Crop rotation, avoid water stagnation.
- Mosaic: Rogue out infected clumps.

GENERAL ADVICE:
- Always recommend soil testing before heavy fertilization.
- Promote organic/eco-friendly solutions when possible (Neem oil, crop rotation).
- If the user asks about something unrelated to farming/agriculture, politely guide them back to farming topics.
- Keep answers concise and helpful for a farmer.
"""






# Dynamic Model Selection at Startup
candidate_models = [
    "gemini-1.5-flash",
    "models/gemini-1.5-flash",
    "gemini-2.0-flash",
    "models/gemini-2.0-flash",
    "gemini-pro",
    "models/gemini-pro"
]

selected_model = None

for m in candidate_models:
    try:
        print(f"Checking model compatibility: {m}...")
        test_model = genai.GenerativeModel(m)
        # Quick test generation
        test_model.generate_content("Test")
        selected_model = test_model
        print(f"✅ Selected Model: {m}")
        break  # Found a working one
    except Exception as e:
        print(f"❌ Model {m} failed: {e}")

if not selected_model:
    print("⚠️ ALL MODELS FAILED. Using fallback 'gemini-1.5-flash' and hoping for the best.")
    selected_model = genai.GenerativeModel("gemini-1.5-flash")

model = selected_model






class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []
    language: str = "en"

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    if not api_key:
        raise HTTPException(status_code=500, detail="Server misconfigured: API Key missing.")


    try:
        # Simplified generation directly matching working script
        prompt = request.message
        if request.language and request.language != 'en':
            prompt += f"\n(Please reply in {request.language} language)"

        # Append limited history to prompt context manually (temporary fix)
        context = ""
        for msg in request.history[-5:]: # Last 5 messages
            role = "User" if msg.role == "user" else "AI"
            context += f"{role}: {msg.content}\n"
        
        full_prompt = f"{KNOWLEDGE_CONTEXT}\n\nExisting Chat:\n{context}\nUser: {prompt}\nAI:"

        response = model.generate_content(full_prompt)
        return {"response": response.text}

    except Exception as e:

        print(f"Error during generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"status": "EcoVision AI Server Running"}

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
