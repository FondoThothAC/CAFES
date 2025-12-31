import os
import sys

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import Session, select
from app.database import engine, Project, User, Document
from app.services.rag import RAGService
import shutil

# Configuration
SOURCE_DIR = "/app/legacy_plans"
ADMIN_USERNAME = "admin"

def migrate_plans():
    rag = RAGService()
    
    with Session(engine) as session:
        # 1. Get Admin User
        user = session.exec(select(User).where(User.username == ADMIN_USERNAME)).first()
        if not user:
            print(f"Error: User '{ADMIN_USERNAME}' not found. Please login/register first.")
            return

        print(f"Migrating plans for user: {user.username}")
        
        # 2. Walk through directory
        count = 0
        for root, dirs, files in os.walk(SOURCE_DIR):
            for file in files:
                if file.startswith('.'): continue # Skip hidden
                
                file_path = os.path.join(root, file)
                filename = os.path.basename(file_path)
                
                # Assume Project Name is Filename without extension
                project_name = os.path.splitext(filename)[0]
                
                # Check if project exists
                existing = session.exec(select(Project).where(Project.name == project_name)).first()
                if existing:
                    print(f"Skipping existing project: {project_name}")
                    continue
                
                # 3. Create Project
                print(f"Creating Project: {project_name}")
                new_project = Project(
                    name=project_name, 
                    description=f"Migrated from legacy file: {filename}",
                    owner_id=user.id
                )
                session.add(new_project)
                session.commit()
                session.refresh(new_project)
                
                # 4. Ingest Document (Simple Text Read for now)
                # Note: In a real scenario, we'd need PyPDF2 or python-docx here.
                # For this demo, we will try to read as text or just index the filename/path metadata
                # to avoid crushing dependencies if libraries aren't installed.
                
                content = f"Legacy Plan: {project_name}.\nFile: {file_path}"
                try:
                    # simplistic read for text/md files, skipped for binary for safety unless we add pypdf
                    pass 
                except:
                    pass
                
                # Ingest to RAG (Context)
                rag.add_document(content, new_project.id, source=filename)
                
                # Add Document Record
                doc = Document(
                    project_id=new_project.id,
                    filename=filename,
                    file_path=file_path
                )
                session.add(doc)
                session.commit()
                count += 1

        print(f"Migration Complete. {count} projects created.")

if __name__ == "__main__":
    migrate_plans()
