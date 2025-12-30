from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv
import os

# Load env before imports
load_dotenv()

from app.services.llm import LLMService
from app.services.inegi import InegiService
from app.prompts.templates import MARKET_ANALYSIS_PROMPT, SWOT_STRATEGY_PROMPT, FINANCIAL_PROMPT

app = FastAPI(title="AI Business Plan Generator")

# Mount Static Files (Frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Services
llm_service = LLMService()
inegi_service = InegiService()

# Request Models
class BusinessInput(BaseModel):
    name: str
    sector: str
    location: str
    idea_description: str
    initial_capital: float
    model_preference: str = "local" # 'local' or 'cloud'
    ollama_model: str = "llama3"

@app.post("/api/generate/market")
async def generate_market(data: BusinessInput):
    # 1. Get Real Data from INEGI
    competitors = inegi_service.analyze_competitors(data.sector, data.location)
    
    # 2. Formulate Prompt
    prompt = MARKET_ANALYSIS_PROMPT.format(
        business_name=data.name,
        sector=data.sector,
        location=data.location,
        business_idea=data.idea_description,
        competitors_count=competitors['count'],
        competitors_names=competitors['names']
    )
    
    # 3. Call AI
    use_online = (data.model_preference == "cloud")
    analysis = llm_service.generate_text(prompt, use_online=use_online, model_name=data.ollama_model)
    
    return {"markdown": analysis, "data": competitors}

@app.post("/api/generate/strategy")
async def generate_strategy(data: BusinessInput):
    prompt = SWOT_STRATEGY_PROMPT.format(
        business_name=data.name,
        business_idea=data.idea_description,
        sector=data.sector,
        location=data.location
    )
    
    use_online = (data.model_preference == "cloud")
    strategy = llm_service.generate_text(prompt, use_online=use_online, model_name=data.ollama_model)
    
    return {"markdown": strategy}

@app.post("/api/generate/financials")
async def generate_financials(data: BusinessInput):
    prompt = FINANCIAL_PROMPT.format(
        business_name=data.name,
        business_model="Standard", # Could be refined
        initial_capital=data.initial_capital
    )
    
    use_online = (data.model_preference == "cloud")
    financials = llm_service.generate_text(prompt, use_online=use_online, model_name=data.ollama_model)
    
    return {"markdown": financials}

@app.get("/api/models")
def get_models():
    """Devuelve la lista de modelos instalados en Ollama"""
    return {"models": llm_service.get_available_models()}

@app.get("/")
def read_root():
    return {"status": "Active", "message": "Go to /static/index.html to use the app"}
