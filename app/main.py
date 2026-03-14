from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict 
from app.services.llm_engine import process_chat
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Saqib AI Portfolio API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = [] 
    session_id: str = "unknown"

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        response_text = await process_chat(request.message, request.history, request.session_id)
        
        return {
            "response": response_text,
            "status": "success"
        }
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))