# ===========================================
# PLAN DE NEGOCIOS - ESTRUCTURA "COSITAS"
# Basado en: Cositas Plan de Negocios 5.docx
# ===========================================

FULL_BUSINESS_PLAN_PROMPT = """
Actúa como un consultor de negocios profesional. Genera un Plan de Negocios COMPLETO para:

Nombre del Producto/Empresa: {business_name}
Idea de Negocio: {description}
Sector: {sector}
Ubicación: {location}
Inversión Inicial Estimada: ${investment}

--- INFORMACIÓN YA DEFINIDA POR EL USUARIO (RESPÉTALA) ---
Misión: {mission}
Visión: {vision}
Valores: {core_values}
Eslogan: {slogan}
Objetivos Definidos: {objectives}
-----------------------------------------------------------

Contexto adicional del proyecto (documentos cargados):
{context}

ESTRUCTURA OBLIGATORIA (usa estos encabezados exactamente):

# 1. Descripción General del Negocio
## Nombre del producto y de la empresa
## Descripción del Producto/Servicio
(Describe la esencia del producto o servicio en 2-3 párrafos)
## Problemas que resuelve e impacto social
(¿Qué dolores del cliente soluciona? ¿Qué impacto positivo genera?)
## Competencia directa e indirecta
(Lista los principales competidores)
## Ventaja competitiva basada en la competencia
(¿Qué hace único a este negocio?)

---

# 2. Planeación Estratégica
## Misión
(Una oración clara del propósito del negocio)
## Visión
(Una oración de a dónde quiere llegar en 5 años)
## Análisis FODA
| Fortalezas | Debilidades |
|------------|-------------|
| ... | ... |

| Oportunidades | Amenazas |
|---------------|----------|
| ... | ... |

## Objetivos a Corto, Mediano y Largo Plazo
1. **Corto Plazo (0-6 meses)**: ...
2. **Mediano Plazo (6-18 meses)**: ...
3. **Largo Plazo (18+ meses)**: ...

---

# 3. Mercado
## Marca, Logotipo y Eslogan
- **Marca**: {business_name}
- **Eslogan sugerido**: (crea uno atractivo)
## Tendencias de Mercado
(Describe 3 tendencias relevantes para el sector en {location})
## Segmento de Clientes
- **Compradores**: (describe el perfil demográfico)
- **Vendedores/Proveedores**: (si aplica)
## Clientes ideales y tempranos
(Describe el Early Adopter perfecto para el negocio)
## Tamaño del Mercado y Nicho
- **Mercado Total Direccionable (TAM)**:
- **Mercado Servible (SAM)**:
- **Mercado Obtenible (SOM)**:
## Análisis Competitivo (Tabla Comparativa)
| Factor | {business_name} | Competidor 1 | Competidor 2 |
|--------|-----------------|--------------|--------------|
| Precio | ... | ... | ... |
| Calidad | ... | ... | ... |
| Ubicación | ... | ... | ... |

## Carencias de la competencia y cómo {business_name} las soluciona
(Explica las debilidades de los competidores y cómo se aprovechan)

---

# 4. Finanzas
## Costos de Arranque
(Tabla con Concepto, Monto)
## Costos Operativos Mensuales
(Tabla con Concepto, Monto)
## Proyección de Ingresos (12 meses)
| Mes | Ventas Estimadas | Gastos | Utilidad |
|-----|------------------|--------|----------|
| 1 | ... | ... | ... |
...
## Punto de Equilibrio
(Calcula en unidades o ventas mensuales)

---

Responde en Markdown profesional. Ve directo al contenido, SIN introducción ni cierre.
"""

# Prompts individuales para módulos estratégicos (opcional, si se usan por separado)

MARKET_ANALYSIS_PROMPT = """
Genera la sección "3. Mercado" del plan de negocios para: {business_name}.
Sector: {sector}. Ubicación: {location}. Idea: {business_idea}.
Datos INEGI: {competitors_count} competidores en zona, ejemplos: {competitors_names}.

Incluye estas secciones con sus encabezados:
## Marca, Logotipo y Eslogan
## Tendencias de Mercado
## Segmento de Clientes
## Tamaño del Mercado y Nicho
## Análisis Competitivo (Tabla Comparativa)
## Carencias de la competencia y solución de {business_name}

Responde en Markdown profesional.
"""

SWOT_STRATEGY_PROMPT = """
Genera la sección "2. Planeación Estratégica" del plan de negocios para: {business_name}.
Idea: {business_idea}. Sector: {sector}. Ubicación: {location}.

Incluye estos encabezados:
## Misión
## Visión
## Análisis FODA (con tablas)
## Objetivos a Corto, Mediano y Largo Plazo

Responde en Markdown profesional.
"""

FINANCIAL_PROMPT = """
Genera la sección "4. Finanzas" del plan de negocios para: {business_name}.
Modelo: {business_model}. Capital Inicial: ${initial_capital}.
Contexto: {context}

Incluye estos encabezados:
## Costos de Arranque (tabla)
## Costos Operativos Mensuales (tabla)
## Proyección de Ingresos a 12 Meses (tabla)
## Punto de Equilibrio

Sé realista con costos en México. Responde en Markdown profesional.
"""

DELTA_MODEL_PROMPT = """
Actúa como estratega del Modelo Delta (MIT). Analiza: {business_name}. Descripción: {description}.
Contexto: {context}

Estructura:
## 1. Mejor Producto (Liderazgo en Costo o Diferenciación)
## 2. Solución Total al Cliente (Cómo reduces sus costos o aumentas sus ganancias)
## 3. Lock-in del Sistema (Barreras de salida, efectos de red)
## Recomendación Estratégica

Responde en Markdown profesional.
"""

BUYER_PERSONA_PROMPT = """
Crea el Buyer Persona para: {business_name} ({sector}), ubicado en {location}.
Contexto: {context}

Incluye estas secciones:
## Datos Demográficos (Edad, Género, Ocupación, Ingresos)
## Psicografía (Intereses, Valores, Estilo de vida)
## Dolores (Pains) y Necesidades (Gains)
## Comportamiento de Compra

Responde en Markdown con una tabla resumen.
"""

FLOWER_SERVICE_PROMPT = """
Diseña la Flor de Servicios para: {business_name}.
Contexto: {context}

Estructura:
## 1. Producto/Servicio Central (Core)
## 2. Servicios Suplementarios Facilitadores
- Información
- Toma de Pedidos
- Facturación
- Pago
## 3. Servicios Suplementarios de Mejora
- Consultas
- Hospitalidad
- Cuidado
- Excepciones

Explica cómo cada pétalo agrega valor. Responde en Markdown.
"""


FINANCIAL_JSON_PROMPT = """
You are a financial analyst. Generate a JSON object with realistic financial estimates for a business plan.
Business: {business_name}
Sector: {sector}
Location: {location}
Description: {description}
Initial Investment: {investment}

Output MUST be valid JSON with this exact structure (no markdown, just JSON code):
{{
    "investmentItems": [
        {{ "id": 1, "name": "Equipment", "type": "Activo Fijo", "amount": 0, "acquisitionSource": "Aportación" }}
    ],
    "recurringExpenses": [
        {{ "id": 1, "name": "Rent", "type": "Fijo", "initialMonthlyAmount": 0, "growthType": "annual", "annualGrowthRates": [5] }}
    ],
    "products": [
        {{
            "id": 1, 
            "name": "Product A", 
            "unitsSoldPerMonth": 100, 
            "markupPercentage": 50,
            "annualSalesGrowthRates": [10],
            "annualVariableCostGrowthRates": [5],
            "annualPriceIncreaseRates": [5],
            "bomItems": [
                {{ "id": 1, "componentName": "Material A", "costType": "Materia Prima", "batchCost": 10, "batchYield": 1 }}
            ]
        }}
    ]
}}

Ensure values are realistic for the Mexican market (MXN/Pesos).
"""
