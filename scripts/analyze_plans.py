from docx import Document
import os

# Key business plan files to analyze
plans = [
    "/app/legacy_plans/Cositas Plan de Negocios 5.docx",
    "/app/legacy_plans/Plan de negocios - Emily's Sweets and Bakes.docx",
    "/app/legacy_plans/PLAN DE NEGOCIOS - AGROAVI.docx",
    "/app/legacy_plans/PROYECTOS/1. CD CAMPO ECOTURISTICO LA SALINA/PROYECTO INTEGRAL  SALINA1.docx",
    "/app/legacy_plans/PROYECTOS/2. CD. ECOTURISMO CARLOS SALINAS DE GORTARI/PROYECTO INTEGRAL CS DE G.docx",
    "/app/legacy_plans/PROYECTOS/8. PAPELERIA SIRENA/ANEXO B.PAPELERIA.docx",
    "/app/legacy_plans/PROYECTOS/COCINA ECONOMICA PROYECTO NACOZARI/ANEXO B. COCINA ECONÓMICA fin.docx",
    "/app/legacy_plans/PROYECTOS/RESTAURANT BAR ACONCHI/Restauran - Bar 2.docx",
    "/app/legacy_plans/PROYECTOS/TALLER CARROCERIA/proyecto de inversion taller de carroceria.docx",
]

# Keywords to detect sections
sections = {
    "1.Desc": ["descripción", "nombre del negocio", "producto", "servicio", "ventaja", "empresa"],
    "2.Estrat": ["misión", "visión", "foda", "objetivos", "dafo", "estrateg"],
    "3.Mercado": ["mercado", "cliente", "competencia", "segmento", "tendencia", "demanda"],
    "4.Equipo": ["equipo", "organigrama", "rol", "puesto", "personal", "organización"],
    "5.Produc": ["producción", "proceso", "recursos", "técnico", "físico", "operacion"],
    "6.Finanz": ["finanz", "costo", "inversión", "proyección", "equilibrio", "corrida", "capital"],
}

print("| Plan | 1.Desc | 2.Estrat | 3.Mercado | 4.Equipo | 5.Produc | 6.Finanz |")
print("|------|--------|----------|-----------|----------|----------|----------|")

for filepath in plans:
    try:
        doc = Document(filepath)
        text = " ".join([p.text.lower() for p in doc.paragraphs])
        
        name = os.path.basename(filepath)[:25]
        row = f"| {name} |"
        
        for sec, keywords in sections.items():
            found = any(kw in text for kw in keywords)
            row += " ✅ |" if found else " ❌ |"
        
        print(row)
    except Exception as e:
        print(f"| {os.path.basename(filepath)[:25]} | Error: {str(e)[:40]} |")
