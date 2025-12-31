import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import Session, text
from app.database import engine

def update_schema():
    with Session(engine) as session:
        print("Adding new columns to Project table...")
        try:
            session.exec(text("ALTER TABLE project ADD COLUMN market_analysis VARCHAR"))
            print("- Added market_analysis")
        except Exception as e:
            print(f"- market_analysis error (maybe exists): {e}")

        try:
            session.exec(text("ALTER TABLE project ADD COLUMN strategy_analysis VARCHAR"))
            print("- Added strategy_analysis")
        except Exception as e:
            print(f"- strategy_analysis error (maybe exists): {e}")
            
        try:
            session.exec(text("ALTER TABLE project ADD COLUMN financial_projections VARCHAR"))
            print("- Added financial_projections")
        except Exception as e:
            print(f"- financial_projections error (maybe exists): {e}")

        try:
            session.exec(text("ALTER TABLE project ADD COLUMN delta_model VARCHAR"))
            print("- Added delta_model")
        except Exception as e:
            print(f"- delta_model error (maybe exists): {e}")

        try:
            session.exec(text("ALTER TABLE project ADD COLUMN buyer_persona VARCHAR"))
            print("- Added buyer_persona")
        except Exception as e:
            print(f"- buyer_persona error (maybe exists): {e}")

        try:
            session.exec(text("ALTER TABLE project ADD COLUMN flower_service VARCHAR"))
            print("- Added flower_service")
        except Exception as e:
            print(f"- flower_service error (maybe exists): {e}")

        session.commit()
        print("Schema update complete.")

if __name__ == "__main__":
    update_schema()
