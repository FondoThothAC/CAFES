MARKET_ANALYSIS_PROMPT = """
Actua como un experto consultor de negocios. Escribe la sección de "Estudio de Mercado" para un plan de negocios con los siguientes datos:

Nombre del Negocio: {business_name}
Sector: {sector}
Ubicación: {location}
Idea de Negocio: {business_idea}

Datos Reales de INEGI (DENUE):
Competidores encontrados en la zona: {competitors_count}
Nombres de algunos competidores: {competitors_names}

Estructura de la respuesta:
1. Análisis del Sector en {location}: Tendencias actuales.
2. Análisis de la Competencia: Basado en los datos provistos, ¿qué tan saturado está el mercado? Menciona a los competidores.
3. Mercado Meta: Describe el perfil del cliente ideal.
4. Estrategia de Precios: Sugerencias basadas en el mercado.

Usa formato Markdown profesional.
"""

SWOT_STRATEGY_PROMPT = """
Actua como un experto estratega de negocios. Desarrolla la "Planeación Estratégica" para:

Nombre: {business_name}
Idea: {business_idea}

Genera:
1. Misión
2. Visión
3. Valores (5 clave)
4. Análisis FODA (Fortalezas, Oportunidades, Debilidades, Amenazas) detallado.
   - Considera factores internos y externos para un negocio de {sector} en {location}.

Usa formato Markdown.
"""

FINANCIAL_PROMPT = """
Actua como un experto financiero. Estima una proyección financiera inicial para:

Negocio: {business_name}
Modelo: {business_model}
Capital Inicial Disponible: ${initial_capital}

Genera una tabla estimada de:
1. Costos de Arranque (Equipamiento, Licencias, Remodelación).
2. Costos Operativos Mensuales (Renta estimada, Salarios, Servicios).
3. Proyección de Ventas Conservadora (Mes 1 al 12).
4. Punto de Equilibrio estimado.

IMPORTANTE: Sé realista con los costos en México. Devuelve la respuesta en formato Markdown con tablas.
"""
