from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, Session, SQLModel, create_engine, Relationship
import os

# --- Models ---

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    pin_hash: str # Storing hashed PIN for security
    
    projects: List["Project"] = Relationship(back_populates="owner")

class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    owner_id: Optional[int] = Field(default=None, foreign_key="user.id")
    owner: Optional[User] = Relationship(back_populates="projects")
    
    # Persistent State for Modules (Text/Markdown)
    market_analysis: Optional[str] = None
    strategy_analysis: Optional[str] = None
    financial_projections: Optional[str] = None
    delta_model: Optional[str] = None
    buyer_persona: Optional[str] = None
    flower_service: Optional[str] = None
    
    # Identity & Strategy (Structured)
    mission: Optional[str] = None
    vision: Optional[str] = None
    core_values: Optional[str] = None
    slogan: Optional[str] = None
    logo_url: Optional[str] = None
    objectives: Optional[str] = None # JSON list of objectives
    
    # Structured Data for Financial Module (JSON)
    financial_data_json: Optional[str] = None # Stores the full state of the Financial Module

    versions: List["ProjectVersion"] = Relationship(back_populates="project")
    documents: List["Document"] = Relationship(back_populates="project")

class ProjectVersion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="versions")
    
    version_number: int
    data_snapshot: str # JSON string of the full project state
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str # Username of who made the change

class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="documents")
    
    filename: str
    file_path: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    embedding_id: Optional[str] = None # ID in ChromaDB

class ProjectAsset(SQLModel, table=True):
    """Organized assets within a project, categorized by type."""
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    
    category: str  # "identity", "research", "finance", "evidence", "documents"
    asset_type: str  # "text", "image", "file", "json"
    name: str
    content: Optional[str] = None  # For text/JSON content
    file_path: Optional[str] = None  # For uploaded files
    metadata_json: Optional[str] = None  # Extra metadata as JSON
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# --- Database Setup ---
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
