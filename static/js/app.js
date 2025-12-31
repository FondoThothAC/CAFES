// State
let currentUser = null;
let currentProject = null;

// --- Authentication ---
// --- Authentication ---
// Check persistent session
document.addEventListener('DOMContentLoaded', () => {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        initApp(currentUser);
    }
});

function initApp(user) {
    document.getElementById('login-modal').style.display = 'none';
    document.getElementById('main-content').classList.remove('hidden');

    if (user.isGuest) {
        document.getElementById('user-display').innerHTML = `👤 Invitado <small>(Solo Lectura)</small> <a href="#" onclick="logout()" style="color: #ffcc00; margin-left:10px;">Salir</a>`;
    } else {
        document.getElementById('user-display').innerHTML = `👤 ${user.username} <a href="#" onclick="logout()" style="color: #ffcc00; margin-left:10px;">Salir</a>`;
    }

    loadProjects();
}

function logout() {
    localStorage.removeItem('currentUser');
    window.location.reload();
}

async function login() {
    const username = document.getElementById('username-input').value;
    const pin = document.getElementById('pin-input').value;
    const errorMsg = document.getElementById('login-error');

    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, pin })
        });

        if (res.ok) {
            const data = await res.json();
            currentUser = data;
            localStorage.setItem('currentUser', JSON.stringify(currentUser));
            initApp(currentUser);
        } else {
            errorMsg.innerText = "Usuario o PIN incorrecto.";
        }
    } catch (e) {
        console.error(e);
        errorMsg.innerText = "Error de conexión.";
    }
}

function loginAsGuest() {
    currentUser = { username: 'guest', isGuest: true };
    localStorage.setItem('currentUser', JSON.stringify(currentUser));
    initApp(currentUser);
}

async function registerUser() {
    const username = document.getElementById('username-input').value;
    const pin = document.getElementById('pin-input').value;

    if (!username || pin.length !== 4) {
        alert("Ingresa un usuario y un PIN de 4 dígitos.");
        return;
    }

    try {
        const res = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, pin })
        });

        if (res.ok) {
            alert("Usuario creado exitosamente. Ahora puedes ingresar.");
        } else {
            const err = await res.json();
            alert("Error: " + err.detail);
        }
    } catch (e) {
        alert("Error de conexión");
    }
}

// --- Project Management ---
async function loadProjects() {
    if (!currentUser) return;

    try {
        let url = `/api/projects/${currentUser.username}`;
        if (currentUser.isGuest) {
            url = `/api/public/projects`;
        }

        const res = await fetch(url);
        if (!res.ok) {
            console.error("Failed to load projects:", await res.text());
            return;
        }
        const projects = await res.json();

        const select = document.getElementById('project-select');
        // Keep "Select..." and "New..." options, remove others
        while (select.options.length > 2) {
            select.remove(1);
        }

        projects.forEach(p => {
            const option = document.createElement('option');
            option.value = p.id;
            option.text = (currentUser.isGuest ? "👁️ " : "") + p.name;
            select.add(option, 1); // Insert after "Select..."
        });

        // Hide "New project" option for guests
        if (currentUser.isGuest) {
            const newOpt = select.querySelector('option[value="new"]');
            if (newOpt) newOpt.disabled = true;
        }

    } catch (e) {
        console.error("Failed to load projects", e);
    }
}

async function switchProject() {
    const select = document.getElementById('project-select');
    const val = select.value;

    // Clear previous results
    document.getElementById('results-section').innerHTML = '';
    document.getElementById('results-section').classList.add('hidden');

    // Hide dashboard initially
    const dashboard = document.getElementById('project-dashboard');
    if (dashboard) dashboard.classList.add('hidden');

    if (val === 'new') {
        const name = prompt("Nombre del nuevo proyecto:");
        if (name) {
            await createProject(name);
        } else {
            select.value = ""; // Reset
        }
    } else if (val) {
        currentProject = { id: val, name: select.options[select.selectedIndex].text };

        try {
            // Fetch saved state
            const res = await fetch(`/api/projects/detail/${val}`);
            if (res.ok) {
                const fullProject = await res.json();

                // Show Dashboard
                if (dashboard) {
                    dashboard.classList.remove('hidden');
                    document.getElementById('dashboard-project-name').textContent = `📁 ${currentProject.name}`;

                    // Update section statuses based on saved modules
                    document.getElementById('sec1-status').textContent = fullProject.market_analysis ? '✅' : '❌';
                    document.getElementById('sec2-status').textContent = fullProject.strategy_analysis ? '✅' : '❌';
                    document.getElementById('sec3-status').textContent = fullProject.buyer_persona ? '✅' : '❌';
                    document.getElementById('sec4-status').textContent = '⏳'; // Equipo - not implemented yet
                    document.getElementById('sec5-status').textContent = '⏳'; // Produccion - not implemented yet
                    document.getElementById('sec6-status').textContent = fullProject.financial_projections ? '✅' : '❌';

                    // Update evidence gallery
                    const gallery = document.getElementById('evidence-gallery');
                    gallery.innerHTML = `
                        <div style="padding: 10px; background: rgba(0,0,0,0.2); border-radius: 5px; min-width: 100px; text-align: center;">
                            💰 <br><small>Cotizaciones</small>
                        </div>
                        <div style="padding: 10px; background: rgba(0,0,0,0.2); border-radius: 5px; min-width: 100px; text-align: center;">
                            📍 <br><small>Mapas</small>
                        </div>
                        <div style="padding: 10px; background: rgba(0,0,0,0.2); border-radius: 5px; min-width: 100px; text-align: center;">
                            📷 <br><small>Fotos Equipo</small>
                        </div>
                        <div style="padding: 10px; background: rgba(0,0,0,0.2); border-radius: 5px; min-width: 100px; text-align: center;">
                            📊 <br><small>Corrida Excel</small>
                        </div>
                    `;
                }

                // Render saved modules (existing logic)
                const renderSaved = (key, title, type) => {
                    if (fullProject[key]) {
                        document.getElementById('results-section').classList.remove('hidden');

                        const cardId = `${type}-result`;
                        const card = document.createElement('div');
                        card.id = cardId;
                        card.className = 'result-card';
                        card.innerHTML = `<h3>✨ Resultado: ${title} (Guardado)</h3><div class="content">${marked.parse(fullProject[key])}</div>`;
                        document.getElementById('results-section').appendChild(card);
                    }
                };

                renderSaved('market_analysis', 'Plan Completo', 'full');
                renderSaved('delta_model', 'Modelo Delta (MIT)', 'delta');
                renderSaved('buyer_persona', 'Buyer Persona', 'persona');
                renderSaved('flower_service', 'Flor de Servicios', 'flower');
                renderSaved('financial_projections', 'Proyecciones Financieras', 'financial');
            }
        } catch (e) {
            console.error(e);
        }
    } else {
        currentProject = null;
    }
}

async function createProject(name) {
    try {
        const res = await fetch('/api/projects', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: name,
                username: currentUser.username,
                description: "Nuevo proyecto"
            })
        });

        if (res.ok) {
            const project = await res.json();
            currentProject = project;
            loadProjects(); // Reload list
            document.getElementById('project-select').value = project.id;
        }
    } catch (e) {
        alert("Error creando proyecto");
    }
}

// --- RAG Upload ---
async function uploadDocument() {
    if (!currentProject) {
        alert("Primero selecciona un proyecto.");
        return;
    }

    const fileInput = document.getElementById('rag-upload');
    const file = fileInput.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    const btn = event.target;
    const originalText = btn.innerText;
    btn.innerText = "Subiendo e Indexando...";
    btn.disabled = true;

    try {
        const res = await fetch(`/api/projects/${currentProject.id}/upload`, {
            method: 'POST',
            body: formData
        });

        if (res.ok) {
            alert("Documento agregado al cerebro del proyecto.");
            fileInput.value = "";
        } else {
            console.error(await res.text());
            alert("Error al subir documento.");
        }
    } catch (e) {
        console.error(e);
        alert("Error de conexión.");
    } finally {
        btn.innerText = originalText;
        btn.disabled = false;
    }
}

// --- Versioning (History) ---
async function showVersions() {
    if (!currentProject) return;

    // Create a modal on the fly or reuse one (simplifying by using alert/prompt for now, or extending the existing modal structure if possible)
    // For better experience, let's inject a modal into the DOM
    let vModal = document.getElementById('versions-modal');
    if (!vModal) {
        vModal = document.createElement('div');
        vModal.id = 'versions-modal';
        vModal.style = "position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.8);z-index:2000;display:flex;justify-content:center;align-items:center;";
        vModal.innerHTML = `
            <div style="background:#1a1a1a;padding:20px;border-radius:10px;width:500px;max-height:80vh;overflow-y:auto;border:1px solid #444;">
                <h3>📜 Historial de Versiones</h3>
                <div id="versions-list" style="margin-top:10px;display:flex;flex-direction:column;gap:10px;">Cargando...</div>
                <button onclick="document.getElementById('versions-modal').style.display='none'" style="margin-top:20px;width:100%;padding:10px;">Cerrar</button>
            </div>
        `;
        document.body.appendChild(vModal);
    } else {
        vModal.style.display = 'flex';
    }

    try {
        const res = await fetch(`/api/projects/${currentProject.id}/versions`);
        const versions = await res.json();
        const listDiv = document.getElementById('versions-list');
        listDiv.innerHTML = '';

        if (versions.length === 0) listDiv.innerHTML = "No hay historial.";

        versions.forEach(v => {
            const item = document.createElement('div');
            item.style = "background:#333;padding:10px;border-radius:5px;display:flex;justify-content:between;align-items:center;";
            item.innerHTML = `
                <div>
                    <strong>v${v.version_number}</strong> - ${new Date(v.created_at).toLocaleString()} <br>
                    <small>Por: ${v.created_by}</small>
                </div>
                ${!currentUser.isGuest ? `<button onclick="restoreVersion(${v.id})" style="background:#0055aa;color:white;border:none;padding:5px 10px;cursor:pointer;">Restaurar</button>` : ''}
            `;
            listDiv.appendChild(item);
        });
    } catch (e) {
        alert("Error cargando versiones");
    }
}

async function restoreVersion(versionId) {
    if (!confirm("⚠️ ¿Estás seguro de restaurar esta versión? Se creará una copia nueva con el estado antiguo.")) return;

    try {
        const res = await fetch(`/api/projects/${currentProject.id}/restore/${versionId}`, { method: 'POST' });
        if (res.ok) {
            alert("Versión restaurada con éxito.");
            document.getElementById('versions-modal').style.display = 'none';
            // Reload project
            const select = document.getElementById('project-select');
            select.dispatchEvent(new Event('change')); // Trigger reload
        } else {
            alert("Error al restaurar.");
        }
    } catch (e) { console.error(e); }
}

// --- Universal Generation Logic ---
async function generateModule(moduleType) {
    if (!currentProject) {
        alert("Por favor selecciona o crea un proyecto primero.");
        return;
    }

    // Auth Check for Guests
    if (currentUser && currentUser.isGuest) {
        if (confirm("🔒 Esta acción requiere iniciar sesión. ¿Deseas salir e ingresar con tu cuenta?")) {
            logout();
        }
        return;
    }

    const btn = event.target;
    // UI State
    const originalText = btn.innerText;
    btn.disabled = true;
    btn.innerText = "Pensando...";

    // Ensure results section is visible
    document.getElementById('results-section').classList.remove('hidden');

    // Collect Data
    const formData = {
        project_id: currentProject.id,
        business_name: document.getElementById('name').value,
        description: document.getElementById('idea').value,
        sector: document.getElementById('sector').value,
        location: document.getElementById('location').value,
        investment_amount: parseFloat(document.getElementById('capital').value) || 0,
        ollama_model: document.getElementById('ollama_model').value
    };

    try {
        const endpoint = `/api/generate/${moduleType}`;
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        const data = await res.json();

        // Dynamically create or update result card
        const cardId = `${moduleType}-result`;
        let card = document.getElementById(cardId);

        if (!card) {
            const resultsSection = document.getElementById('results-section');
            card = document.createElement('div');
            card.id = cardId;
            card.className = 'result-card';
            card.innerHTML = `<h3>✨ Resultado: ${originalText}</h3><div class="content"></div>`;
            resultsSection.appendChild(card);
        }

        const contentDiv = card.querySelector('.content');
        contentDiv.innerHTML = marked.parse(data.markdown);
        card.scrollIntoView({ behavior: 'smooth', block: 'start' });

    } catch (error) {
        alert("Error: " + error.message);
    } finally {
        btn.disabled = false;
        btn.innerText = originalText;
    }
}


// Load models on startup
document.addEventListener('DOMContentLoaded', async () => {
    const select = document.getElementById('ollama_model');
    try {
        const res = await fetch('/api/models');
        const data = await res.json();
        select.innerHTML = '';
        if (data.models && data.models.length > 0) {
            data.models.forEach(model => {
                const opt = document.createElement('option');
                opt.value = model;
                opt.text = model;
                select.appendChild(opt);
            });
        } else {
            select.innerHTML = '<option>No se encontraron modelos</option>';
        }
    } catch (e) {
        select.innerHTML = '<option value="llama3">Error (Default: llama3)</option>';
    }
});

function toggleModelInput() {
    const modelType = document.querySelector('input[name="model_type"]:checked')?.value;
    const inputGroup = document.getElementById('ollama-model-group');
    if (modelType === 'local' && inputGroup) {
        inputGroup.classList.remove('hidden');
    } else if (inputGroup) {
        inputGroup.classList.add('hidden');
    }
}

function openFinancialModule() {
    if (!currentProject || !currentProject.id) {
        alert("Primero selecciona o crea un proyecto.");
        return;
    }
    // Open the React app with the project ID
    window.open(`/corrida?project_id=${currentProject.id}`, '_blank');
}

function openTool(path) {
    if (!currentProject || !currentProject.id) {
        alert("Primero selecciona o crea un proyecto.");
        return;
    }
    window.open(`${path}?project_id=${currentProject.id}`, '_blank');
}
