document.getElementById('business-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    // UI State
    const btn = document.getElementById('generate-btn');
    const resultsSection = document.getElementById('results-section');
    const loader = document.getElementById('loader');
    const loaderText = document.getElementById('loader-text');

    btn.disabled = true;
    btn.innerText = "Generando...";
    resultsSection.classList.remove('hidden');
    loader.classList.remove('hidden');

    // Collect Data
    const formData = {
        name: document.getElementById('name').value,
        idea_description: document.getElementById('idea').value,
        sector: document.getElementById('sector').value,
        location: document.getElementById('location').value,
        initial_capital: parseFloat(document.getElementById('capital').value),
        model_preference: document.querySelector('input[name="model_type"]:checked').value,
        ollama_model: document.getElementById('ollama_model').value
    };

    try {
        // Step 1: Market Analysis
        loaderText.innerText = "Consultando INEGI y Analizando Mercado...";
        const marketRes = await fetch('/api/generate/market', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        const marketData = await marketRes.json();
        renderResult('market-result', marketData.markdown);

        // Step 2: Strategy
        loaderText.innerText = "Diseñando Estrategia y FODA...";
        const strategyRes = await fetch('/api/generate/strategy', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        const strategyData = await strategyRes.json();
        renderResult('strategy-result', strategyData.markdown);

        // Step 3: Financials
        loaderText.innerText = "Calculando Proyecciones Financieras...";
        const finRes = await fetch('/api/generate/financials', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        const finData = await finRes.json();
        renderResult('financial-result', finData.markdown);

    } catch (error) {
        alert("Ocurrió un error: " + error.message);
    } finally {
        loader.classList.add('hidden');
        btn.disabled = false;
        btn.innerText = "Generar Nuevamente";
    }
});

function renderResult(elementId, markdownText) {
    const card = document.getElementById(elementId);
    const contentDiv = card.querySelector('.content');
    card.classList.remove('hidden');
    contentDiv.innerHTML = marked.parse(markdownText);

    // Smooth scroll to new content
    card.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Load models on startup
document.addEventListener('DOMContentLoaded', async () => {
    const select = document.getElementById('ollama_model');

    try {
        const res = await fetch('/api/models');
        const data = await res.json();

        select.innerHTML = ''; // Clear loading

        if (data.models && data.models.length > 0) {
            data.models.forEach(model => {
                const option = document.createElement('option');
                option.value = model;
                option.text = model;
                select.appendChild(option);
            });
        } else {
            const option = document.createElement('option');
            option.text = "No se encontraron modelos (instala llama3)";
            select.appendChild(option);
        }
    } catch (e) {
        console.error("Error loading models", e);
        select.innerHTML = '<option value="llama3">Error cargando (Usando Default: llama3)</option>';
    }
});

function toggleModelInput() {
    const modelType = document.querySelector('input[name="model_type"]:checked').value;
    const inputGroup = document.getElementById('ollama-model-group');
    if (modelType === 'local') {
        inputGroup.classList.remove('hidden');
    } else {
        inputGroup.classList.add('hidden');
    }
}
