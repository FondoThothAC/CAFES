import os
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import Annotated, List, Optional
from pydantic import BaseModel

from app.services.llm import LLMService
from app.services.inegi import InegiService, ACTIVITY_SECTORS, GEO_CODES
from app.services.catalogs import STATES, SCIAN_CODES, get_sector_tree
from app.services.banxico import BanxicoService
from app.services.financial_engine import FinancialEngine, ProjectData
from app.services.rag import RAGService
from app.services import auth
from app.database import create_db_and_tables, get_session, User, Project, ProjectVersion, Document, ProjectAsset
from app.prompts import templates

app = FastAPI(title="AI Business Plan Generator", version="2.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services
llm_service = LLMService()
inegi_service = InegiService()
banxico_service = BanxicoService()
rag_service = RAGService()

# --- Startup ---
@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    # Create default admin if not exists (Optional)
    session = next(get_session())
    auth_service = auth.AuthService(session)
    if not auth_service.get_user_by_username("admin"):
        auth_service.create_user("admin", "1234") # Default PIN

# --- Dependencies ---
SessionDep = Annotated[Session, Depends(get_session)]

def get_current_user(username: str, pin: str, session: SessionDep):
    auth_service = auth.AuthService(session)
    user = auth_service.authenticate_user(username, pin)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    return user

# --- Pydantic Models for API ---
class LoginRequest(BaseModel):
    username: str
    pin: str

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    username: str # For simplicity in this demo, usually from token

class ProjectUpdate(BaseModel):
    mission: Optional[str] = None
    vision: Optional[str] = None
    core_values: Optional[str] = None
    slogan: Optional[str] = None
    logo_url: Optional[str] = None
    objectives: Optional[str] = None

class AssetCreate(BaseModel):
    category: str  # "identity", "research", "finance", "evidence", "documents"
    asset_type: str  # "text", "image", "file", "json"
    name: str
    content: Optional[str] = None
    file_path: Optional[str] = None
    metadata_json: Optional[str] = None

class BusinessInput(BaseModel):
    project_id: int
    business_name: str
    sector: str
    location: str
    description: str
    investment_amount: float
    ollama_model: str = "llama3"

# --- Endpoints: Auth ---
@app.post("/api/auth/login")
def login(request: LoginRequest, session: SessionDep):
    auth_service = auth.AuthService(session)
    user = auth_service.authenticate_user(request.username, request.pin)
    if not user:
         raise HTTPException(status_code=401, detail="Invalid PIN")
    return {"message": "Login successful", "user_id": user.id, "username": user.username}

@app.post("/api/auth/register")
def register(request: LoginRequest, session: SessionDep):
    auth_service = auth.AuthService(session)
    if auth_service.get_user_by_username(request.username):
        raise HTTPException(status_code=400, detail="User already exists")
    user = auth_service.create_user(request.username, request.pin)
    return {"message": "User created", "user_id": user.id}

# --- Endpoints: Projects ---
@app.post("/api/projects")
def create_project(project: ProjectCreate, session: SessionDep):
    user = session.exec(select(User).where(User.username == project.username)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_project = Project(name=project.name, description=project.description, owner_id=user.id)
    session.add(new_project)
    session.commit()
    session.refresh(new_project)

    # Create Initial Version
    initial_snapshot = new_project.model_dump_json() # Serializes current state
    version = ProjectVersion(
        project_id=new_project.id,
        version_number=1,
        data_snapshot=initial_snapshot,
        created_by=user.username
    )
    session.add(version)
    session.commit()
    
    return new_project

@app.patch("/api/projects/{project_id}")
def update_project(project_id: int, project_update: ProjectUpdate, session: SessionDep):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_data = project_update.model_dump(exclude_unset=True)
    for key, value in project_data.items():
        setattr(project, key, value)
        
    session.add(project)
    session.commit()
    session.refresh(project)
    return project

# --- Endpoints: Project Assets ---
@app.get("/api/projects/{project_id}/assets")
def list_project_assets(project_id: int, category: Optional[str] = None, session: Session = Depends(get_session)):
    """List assets for a project, optionally filtered by category."""
    query = select(ProjectAsset).where(ProjectAsset.project_id == project_id)
    if category:
        query = query.where(ProjectAsset.category == category)
    assets = session.exec(query).all()
    return assets

@app.post("/api/projects/{project_id}/assets")
def create_project_asset(project_id: int, asset: AssetCreate, session: Session = Depends(get_session)):
    """Create a new asset for a project."""
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    new_asset = ProjectAsset(
        project_id=project_id,
        category=asset.category,
        asset_type=asset.asset_type,
        name=asset.name,
        content=asset.content,
        file_path=asset.file_path,
        metadata_json=asset.metadata_json
    )
    session.add(new_asset)
    session.commit()
    session.refresh(new_asset)
    return new_asset

@app.delete("/api/projects/{project_id}/assets/{asset_id}")
def delete_project_asset(project_id: int, asset_id: int, session: Session = Depends(get_session)):
    """Delete an asset from a project."""
    asset = session.get(ProjectAsset, asset_id)
    if not asset or asset.project_id != project_id:
        raise HTTPException(status_code=404, detail="Asset not found")
    session.delete(asset)
    session.commit()
    return {"message": "Asset deleted"}

@app.get("/api/projects/{username}")
def list_projects(username: str, session: SessionDep):
    user = session.exec(select(User).where(User.username == username)).first()
    if not user:
         raise HTTPException(status_code=404, detail="User not found")
    return user.projects

@app.get("/api/public/projects")
def list_public_projects(session: SessionDep):
    """List all projects for guest users (simplified for demo)."""
    # In a real app, you'd filter by is_public=True
    projects = session.exec(select(Project)).all()
    return projects

# --- Endpoints: Versioning ---
@app.get("/api/projects/{project_id}/versions")
def get_project_versions(project_id: int, session: SessionDep):
    versions = session.exec(select(ProjectVersion).where(ProjectVersion.project_id == project_id).order_by(ProjectVersion.version_number.desc())).all()
    return versions

@app.post("/api/projects/{project_id}/restore/{version_id}")
def restore_project_version(project_id: int, version_id: int, session: SessionDep):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    version = session.get(ProjectVersion, version_id)
    if not version or version.project_id != project_id:
        raise HTTPException(status_code=404, detail="Version not found")
    
    # Parse snapshot and update project fields
    import json
    data = json.loads(version.data_snapshot)
    
    # Update fields (excluding ID, owner, metadata)
    project.name = data.get('name', project.name)
    project.description = data.get('description', project.description)
    project.market_analysis = data.get('market_analysis')
    project.strategy_analysis = data.get('strategy_analysis')
    project.financial_projections = data.get('financial_projections')
    project.delta_model = data.get('delta_model')
    project.buyer_persona = data.get('buyer_persona')
    project.flower_service = data.get('flower_service')
    
    # Create a NEW version marking the restore
    last_version = session.exec(select(ProjectVersion).where(ProjectVersion.project_id == project_id).order_by(ProjectVersion.version_number.desc())).first()
    new_v_num = (last_version.version_number + 1) if last_version else 1
    
    new_version = ProjectVersion(
        project_id=project.id,
        version_number=new_v_num,
        data_snapshot=project.model_dump_json(),
        created_by="system_restore"
    )
    
    session.add(project)
    session.add(new_version)
    session.commit()
    session.refresh(project)
    
    return {"message": f"Restored to version {version.version_number}", "project": project}

# --- Endpoints: RAG & Documents ---
@app.post("/api/projects/{project_id}/upload")
async def upload_document(project_id: int, session: SessionDep, file: UploadFile = File(...)):
    content = await file.read()
    
    # Simple text extraction (replace with better logic for PDFs later)
    text_content = ""
    try:
        text_content = content.decode("utf-8")
    except:
        # If binary/PDF, we might need pdfplumber/pypdf here. 
        # For now, assuming basic text or just passing a placeholder
        text_content = f"Document content for {file.filename}" 

    # Add to RAG
    rag_service.add_document(text_content, project_id, source=file.filename)
    
    # Record in DB
    doc = Document(project_id=project_id, filename=file.filename, file_path="memory")
    session.add(doc)
    session.commit()
    
    return {"message": "Document processed", "filename": file.filename}

# --- Endpoints: AI Generation (Updated with RAG) ---

@app.get("/api/models")
def get_models():
    return llm_service.get_available_models()

@app.post("/api/generate/market")
def generate_market(data: BusinessInput, session: SessionDep):
    # 1. Get Hard Data
    competitors = inegi_service.analyze_competitors(data.sector, data.location)
    
    # 2. Get RAG Context
    rag_context = rag_service.query_context(f"{data.sector} {data.description}", data.project_id)
    
    # 3. Construct Prompt
    prompt = templates.MARKET_ANALYSIS_PROMPT.format(
        business_name=data.business_name,
        sector=data.sector,
        location=data.location,
        description=data.description,
        competitors_count=competitors["count"],
        competitors_list=competitors["names"],
        context=rag_context or "No specific context provided."
    )
    
    # 4. Generate
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    return {"markdown": response}

@app.post("/api/generate/strategy")
def generate_strategy(data: BusinessInput, session: SessionDep):
    rag_context = rag_service.query_context("Strategy Mission Vision SWOT", data.project_id)
    
    prompt = templates.SWOT_STRATEGY_PROMPT.format(
        business_name=data.business_name,
        business_idea=data.description,
        sector=data.sector,
        location=data.location,
        context=rag_context or "No specific context provided."
    )
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save State
    project = session.get(Project, data.project_id)
    if project:
        project.strategy_analysis = response
        session.add(project)
        session.commit()
    
    return {"markdown": response}

@app.post("/api/generate/full_plan")
def generate_full_plan(data: BusinessInput, session: SessionDep):
    """Genera un Plan de Negocios completo con formato 'Cositas'."""
    
    # Fetch project to get existing identity data
    project = session.get(Project, data.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    rag_context = rag_service.query_context(f"{data.description} {data.sector}", data.project_id)
    
    prompt = templates.FULL_BUSINESS_PLAN_PROMPT.format(
        business_name=data.business_name,
        description=data.description,
        sector=data.sector,
        location=data.location,
        investment=data.investment_amount,
        mission=project.mission or "(No definida aún)",
        vision=project.vision or "(No definida aún)",
        core_values=project.core_values or "(No definidos aún)",
        slogan=project.slogan or "(Sin eslogan)",
        objectives=project.objectives or "(Sin objetivos definidos)",
        context=rag_context or "No specific context provided."
    )
    
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save all sections (the full plan is a complete document)
    project.market_analysis = response # Store full plan here for now
    session.add(project)
    session.commit()
        
    return {"markdown": response}

@app.post("/api/generate/financials")
def generate_financials(data: BusinessInput, session: SessionDep):
    rag_context = rag_service.query_context("Financials Costs Investment", data.project_id)
    
    prompt = templates.FINANCIAL_PROMPT.format(
        business_name=data.business_name,
        investment=data.investment_amount,
        description=data.description,
        context=rag_context or "No specific context provided."
    )
    
    text_response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save State
    project = session.get(Project, data.project_id)
    if project:
        project.financial_projections = text_response
        session.add(project)
        session.commit()
        
    return {"markdown": text_response}

# --- Strategic Modules Endpoints ---

    return {"markdown": response}


@app.post("/api/generate/financial-data")
def generate_financial_data_json(data: BusinessInput, session: SessionDep):
    """Generates structured JSON data for the financial module (auto-fill)."""
    # 1. Get RAG Context (Prices, Competitors)
    rag_context = rag_service.query_context(f"Prices Costs Menu Competitors {data.sector}", data.project_id)
    
    # 2. Prompt
    prompt = templates.FINANCIAL_JSON_PROMPT.format(
        business_name=data.business_name,
        sector=data.sector,
        location=data.location,
        description=data.description,
        investment=data.investment_amount
    )
    
    # 3. Generate
    # Note: We ask the LLM for JSON. We might need to clean the response if it includes markdown fences.
    response_text = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # 4. Clean JSON (Basic cleanup)
    import json
    import re
    
    json_str = response_text
    # Remove markdown code blocks if present
    match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
    if match:
        json_str = match.group(1)
    else:
        # Try finding the first { and last }
        start = response_text.find('{')
        end = response_text.rfind('}')
        if start != -1 and end != -1:
            json_str = response_text[start:end+1]
            
    # Validate JSON
    try:
        financial_data = json.loads(json_str)
    except json.JSONDecodeError:
        # Fallback or error
        print(f"Failed to parse JSON from LLM: {json_str}")
        return {"error": "Failed to generate valid JSON", "raw": response_text}

    # 5. Save Structured Data
    project = session.get(Project, data.project_id)
    if project:
        project.financial_data_json = json.dumps(financial_data) # Store as string
        session.add(project)
        session.commit()
        
    return {"json": financial_data}

@app.post("/api/generate/delta")
def generate_delta_model(data: BusinessInput, session: SessionDep):
    context = rag_service.query_context("Strategy Competitive Advantage", data.project_id)
    prompt = templates.DELTA_MODEL_PROMPT.format(
        business_name=data.business_name,
        description=data.description,
        context=context or "No context."
    )
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save State
    project = session.get(Project, data.project_id)
    if project:
        project.delta_model = response
        session.add(project)
        session.commit()
    
    return {"markdown": response}

@app.post("/api/generate/persona")
def generate_buyer_persona(data: BusinessInput, session: SessionDep):
    context = rag_service.query_context("Target Audience Customer Profile", data.project_id)
    prompt = templates.BUYER_PERSONA_PROMPT.format(
        business_name=data.business_name,
        sector=data.sector,
        location=data.location,
        context=context or "No context."
    )
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save State
    project = session.get(Project, data.project_id)
    if project:
        project.buyer_persona = response
        session.add(project)
        session.commit()
        
    return {"markdown": response}

@app.post("/api/generate/flower")
def generate_flower_service(data: BusinessInput, session: SessionDep):
    context = rag_service.query_context("Services Products Value", data.project_id)
    prompt = templates.FLOWER_SERVICE_PROMPT.format(
        business_name=data.business_name,
        context=context or "No context."
    )
    response = llm_service.generate_text(prompt, model_name=data.ollama_model)
    
    # Save State
    project = session.get(Project, data.project_id)
    if project:
        project.flower_service = response
        session.add(project)
        session.commit()
        
    return {"markdown": response}

@app.get("/api/projects/detail/{project_id}")
def get_project_detail(project_id: int, session: SessionDep):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


# --- INEGI Demographics API ---

@app.get("/api/inegi/filters")
def get_inegi_filters():
    """Get available INEGI demographic filter options."""
    return inegi_service.get_filter_options()


@app.get("/api/inegi/demographics/{geo_code}")
def get_inegi_demographics(geo_code: str = "2603000"):
    """Get demographic data for a geographic area (default: Hermosillo)."""
    return inegi_service.get_demographics(geo_code)


@app.get("/api/inegi/kpis/{geo_code}")
def get_inegi_kpis(geo_code: str = "26030"):
    """Get Market KPIs (Spending, Income, Inflation) for an area."""
    return inegi_service.get_kpis(geo_code)



@app.get("/api/inegi/indicator/{indicator_id}")
def get_inegi_indicator(indicator_id: str, geo_code: str = "2603000"):
    """Get a specific INEGI indicator."""
    from app.services.inegi import DEMOGRAPHIC_INDICATORS
    
    # Allow querying by name or ID
    if indicator_id in DEMOGRAPHIC_INDICATORS:
        indicator_id = DEMOGRAPHIC_INDICATORS[indicator_id]
    
    result = inegi_service.get_indicator(indicator_id, geo_code)
    if result:
        return result
    raise HTTPException(status_code=404, detail="Indicator not found or INEGI API error")


class EvidenceUpload(BaseModel):
    project_id: int
    evidence_type: str  # screenshot, map, photo, quote
    image_data: str  # Base64 encoded image
    description: Optional[str] = None


@app.post("/api/evidence/save")
def save_evidence(data: EvidenceUpload, session: SessionDep):
    """Save a screenshot/evidence image for a project."""
    import base64
    import uuid
    from datetime import datetime
    
    project = session.get(Project, data.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Decode and save image
    try:
        image_data = base64.b64decode(data.image_data.split(",")[-1])
        filename = f"evidence_{data.evidence_type}_{uuid.uuid4().hex[:8]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = f"static/evidence/{filename}"
        
        # Ensure directory exists
        os.makedirs("static/evidence", exist_ok=True)
        
        with open(filepath, "wb") as f:
            f.write(image_data)
        
        return {
            "success": True,
            "filename": filename,
            "path": f"/static/evidence/{filename}",
            "type": data.evidence_type,
            "description": data.description
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving evidence: {str(e)}")


@app.get("/api/evidence/{project_id}")
def get_evidence(project_id: int):
    """Get all evidence files for a project."""
    import glob
    
    evidence_dir = "static/evidence"
    if not os.path.exists(evidence_dir):
        return {"files": []}
    
    files = glob.glob(f"{evidence_dir}/evidence_*_{project_id}_*.png")
    return {
        "files": [{"path": f"/{f}", "name": os.path.basename(f)} for f in files]
    }


# --- Banxico API (Real-time Economic Data) ---

@app.get("/api/banxico/panel")
def get_banxico_panel():
    """Get economic indicators panel (exchange rate, inflation, interest rates)."""
    return banxico_service.get_panel_economico()


@app.get("/api/banxico/tipo-cambio")
def get_tipo_cambio():
    """Get current USD/MXN exchange rate from Banxico."""
    return banxico_service.get_tipo_cambio()


@app.get("/api/banxico/inflacion")
def get_inflacion():
    """Get current inflation rate from Banxico."""
    return banxico_service.get_inflacion()


@app.get("/api/banxico/tasa")
def get_tasa_interes():
    """Get current interest rate from Banxico."""
    return banxico_service.get_tasa_interes()


@app.get("/api/banxico/salario-minimo")
def get_salario_minimo():
    """Get current minimum wage from Banxico."""
    return banxico_service.get_salario_minimo()


@app.get("/api/banxico/serie/{serie_id}")
def get_banxico_serie(serie_id: str, limit: int = 10):
    """Get specific Banxico data series."""
    result = banxico_service.get_serie(serie_id, limit)
    if result:
        return result
    raise HTTPException(status_code=404, detail="Serie not found")


# --- DENUE API (Competitor Analysis) ---

@app.get("/api/denue/search")
def search_denue_competitors(keyword: str = "cafe", lat: float = 29.072967, 
                              lon: float = -110.955919, radius: int = 2000):
    """Search businesses near coordinates using DENUE."""
    return inegi_service.get_competitors(keyword, lat, lon, radius)


@app.get("/api/denue/area-activity")
def search_by_area_activity(area: str = "26030", activity: str = "722", 
                             keyword: str = "", estrato: str = ""):
    """
    Search businesses by area and economic activity (SCIAN code).
    Area codes: 26=Sonora, 26030=Hermosillo
    Activity codes: 722=Alimentos, 7221=Restaurantes, 46=Comercio
    """
    return inegi_service.search_by_area_activity(area, activity, keyword, estrato=estrato)


@app.get("/api/denue/count")
def count_denue_businesses(area: str = "26030", activity: str = "todos", estrato: str = "todos"):
    """Count businesses in an area by activity and size."""
    count = inegi_service.count_businesses(area, activity, estrato)
    return {"area": area, "activity": activity, "estrato": estrato, "count": count}


@app.get("/api/denue/detail/{clave}")
def get_business_detail(clave: str):
    """Get detailed info for a specific business by CLEE key."""
    result = inegi_service.get_business_detail(clave)
    if result:
        return result
    raise HTTPException(status_code=404, detail="Business not found")


@app.get("/api/denue/sectors")
def get_activity_sectors():
    """Get available SCIAN activity sector codes (full catalog)."""
    return {
        "sectors": SCIAN_CODES,  # Full SCIAN catalog from catalogs.py
        "geo_codes": GEO_CODES,  # Legacy Sonora codes (deprecated, use states)
        "states": STATES,        # All 32 Mexican states
    }

@app.get("/api/inegi/states")
def get_states():
    """Get all 32 Mexican states with INEGI codes."""
    return [{"code": k, "name": v} for k, v in STATES.items()]

@app.get("/api/inegi/scian")
def get_scian_tree():
    """Get SCIAN codes as hierarchical tree for UI dropdowns."""
    return get_sector_tree()

@app.get("/api/inegi/scian/flat")
def get_scian_flat():
    """Get all SCIAN codes as flat list for search."""
    return [{"code": k, "name": v} for k, v in SCIAN_CODES.items()]


# Frontend Integration: Corrida Neo Proyecto
frontend_path = "frontend/corrida-neo-proyecto/dist"
if os.path.exists(frontend_path):
    app.mount("/corrida", StaticFiles(directory=frontend_path, html=True), name="corrida")

# Static Files (Legacy Frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/", StaticFiles(directory="static", html=True), name="static_root")


