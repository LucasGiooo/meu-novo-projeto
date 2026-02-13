const API_URL = 'http://localhost:5000';

// DOM Elements
const contentArea = document.getElementById('content-area');
const modalContainer = document.getElementById('modal-container');
const modalBody = document.getElementById('modal-body');
const closeModalBtn = document.querySelector('.close-modal');
const pageTitle = document.getElementById('page-title');
const navLinks = document.querySelectorAll('.nav-links li');
const authContainer = document.getElementById('auth-container');
const appContainer = document.getElementById('app-container');
const logoutBtn = document.getElementById('logout-btn');

// State
let currentPage = 'dashboard';
let currentUserId = localStorage.getItem('user_id');

// --- INITIALIZATION ---
init();

async function init() {
    if (!currentUserId) {
        showAuth();
    } else {
        showApp();
        await applySettings();
        renderPage();
    }
}

function showAuth() {
    appContainer.classList.add('hidden');
    authContainer.classList.remove('hidden');
    renderLogin();
}

function showApp() {
    authContainer.classList.add('hidden');
    appContainer.classList.remove('hidden');
}

// --- NAVIGATION ---
navLinks.forEach(link => {
    link.addEventListener('click', () => {
        if (link.id === 'logout-btn') {
            logout();
            return;
        }
        navLinks.forEach(l => l.classList.remove('active'));
        link.classList.add('active');
        currentPage = link.dataset.page;
        renderPage();
    });
});

function logout() {
    localStorage.removeItem('user_id');
    localStorage.removeItem('username');
    location.reload();
}

// --- AUTH PAGES ---
function renderLogin() {
    authContainer.innerHTML = `
        <div class="auth-box">
            <h2>Bem-vindo</h2>
            <form onsubmit="handleLogin(event)">
                <input type="text" name="username" placeholder="Usuário" required>
                <input type="password" name="password" placeholder="Senha" required>
                <button type="submit">Entrar</button>
            </form>
            <div class="auth-switch">
                Não tem conta? <a onclick="renderRegister()">Cadastre-se</a>
            </div>
        </div>
    `;
}

function renderRegister() {
    authContainer.innerHTML = `
        <div class="auth-box">
            <h2>Criar Conta</h2>
            <form onsubmit="handleRegister(event)">
                <input type="text" name="username" placeholder="Usuário" required>
                <input type="password" name="password" placeholder="Senha" required>
                <button type="submit">Cadastrar</button>
            </form>
            <div class="auth-switch">
                Já tem conta? <a onclick="renderLogin()">Voltar para Login</a>
            </div>
        </div>
    `;
}

async function handleLogin(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const res = await fetch(`${API_URL}/login`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        const json = await res.json();

        if (res.ok) {
            localStorage.setItem('user_id', json.user_id);
            localStorage.setItem('username', json.username);
            currentUserId = json.user_id;
            init();
        } else {
            alert(json.error || 'Erro ao entrar');
        }
    } catch (err) {
        alert('Erro de conexão');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const res = await fetch(`${API_URL}/register`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        const json = await res.json();

        if (res.ok) {
            alert('Cadastro realizado com sucesso! Faça login.');
            renderLogin();
        } else {
            alert(json.error || 'Erro ao cadastrar');
        }
    } catch (err) {
        alert('Erro de conexão');
    }
}

// --- SETTINGS ---
async function applySettings() {
    try {
        const res = await fetch(`${API_URL}/settings`, {
            headers: { 'X-User-ID': currentUserId }
        });
        if (res.ok) {
            const settings = await res.json();
            document.documentElement.style.setProperty('--primary-color', settings.primary_color);
            document.documentElement.style.setProperty('--secondary-color', settings.secondary_color);

            const logoTitle = document.querySelector('.logo h2');
            if (logoTitle) logoTitle.textContent = settings.app_name;

            document.title = settings.app_name;
        }
    } catch (err) {
        console.error('Failed to load settings', err);
    }
}

async function renderSettings() {
    pageTitle.textContent = 'Personalização';

    try {
        const res = await fetch(`${API_URL}/settings`, {
            headers: { 'X-User-ID': currentUserId }
        });
        const settings = await res.json();

        contentArea.innerHTML = `
            <div class="settings-form">
                <form onsubmit="handleUpdateSettings(event)">
                    <div class="settings-group">
                        <label>Nome do Ateliê</label>
                        <input type="text" name="app_name" value="${settings.app_name || ''}" required>
                    </div>
                    <div class="settings-group">
                        <label>Cor Primária</label>
                        <input type="color" name="primary_color" value="${settings.primary_color || '#4f46e5'}">
                    </div>
                    <div class="settings-group">
                        <label>Cor Secundária</label>
                        <input type="color" name="secondary_color" value="${settings.secondary_color || '#ec4899'}">
                    </div>
                    <button type="submit" class="btn-primary">Salvar Alterações</button>
                </form>
            </div>
        `;
    } catch (err) {
        contentArea.innerHTML = '<p class="error">Erro ao carregar configurações</p>';
    }
}

async function handleUpdateSettings(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const res = await fetch(`${API_URL}/settings`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-User-ID': currentUserId
            },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            alert('Configurações salvas!');
            await applySettings(); // Re-apply immediately
        } else {
            alert('Erro ao salvar configurações');
        }
    } catch (err) {
        alert('Erro de conexão');
    }
}

// --- RENDER PAGES ---
function renderPage() {
    // If getting logged out mostly
    if (!currentUserId && currentPage !== 'dashboard') return;

    if (currentPage === 'settings') {
        renderSettings();
        return;
    }

    contentArea.innerHTML = '<div class="loading">Carregando...</div>';

    switch (currentPage) {
        case 'dashboard':
            pageTitle.textContent = 'Visão Geral';
            renderDashboard();
            break;
        case 'clients':
            pageTitle.textContent = 'Gestão de Clientes';
            renderClients();
            break;
        case 'services':
            pageTitle.textContent = 'Serviços do Ateliê';
            renderServices();
            break;
        case 'financial':
            pageTitle.textContent = 'Financeiro';
            renderFinancial();
            break;
    }
}

// --- DASHBOARD ---
async function renderDashboard() {
    try {
        const [services, clients] = await Promise.all([
            fetch(`${API_URL}/services`).then(r => r.json()),
            fetch(`${API_URL}/clients`).then(r => r.json())
        ]);

        const pendingServices = services.filter(s => s.status === 'Pendente').length;
        const totalClients = clients.length;

        contentArea.innerHTML = `
            <div class="dashboard-grid">
                <div class="card stat-card">
                    <h3>Serviços Pendentes</h3>
                    <div class="value">${pendingServices}</div>
                </div>
                <div class="card stat-card">
                    <h3>Total de Clientes</h3>
                    <div class="value">${totalClients}</div>
                </div>
                 <div class="card stat-card">
                    <h3>Serviços Entregues</h3>
                    <div class="value">${services.filter(s => s.status === 'Entregue').length}</div>
                </div>
            </div>
            
            <div class="list-container">
                <h3>Próximos Prazos</h3>
                ${renderServicesTable(services.slice(0, 5))} 
            </div>
        `;
    } catch (e) {
        contentArea.innerHTML = `<p class="error">Erro ao carregar dashboard: ${e}</p>`;
    }
}

// --- CLIENTS ---
async function renderClients() {
    const clients = await fetch(`${API_URL}/clients`).then(r => r.json());

    contentArea.innerHTML = `
        <div class="list-container">
            <div class="action-bar">
                <h3>Lista de Clientes</h3>
                <button class="btn-primary" onclick="openClientModal()">
                    <i class="fa-solid fa-plus"></i> Novo Cliente
                </button>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Nome</th>
                        <th>Telefone</th>
                        <th>Endereço</th>
                        <th>Aniversário</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody>
                    ${clients.map(c => `
                        <tr>
                            <td>${c.name}</td>
                            <td>${c.phone}</td>
                            <td>${c.address || '-'}</td>
                             <td>${c.birthday ? new Date(c.birthday).toLocaleDateString('pt-BR') : '-'}</td>
                            <td>
                                <button class="btn-sm" onclick='editClient(${JSON.stringify(c)})'><i class="fa-solid fa-pen"></i></button>
                                <button class="btn-sm btn-danger" onclick="deleteClient(${c.id})"><i class="fa-solid fa-trash"></i></button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

// Global state for edits
let editingClientId = null;
let editingServiceId = null;

async function deleteClient(id) {
    if (!confirm("Tem certeza? Isso apagará todos os serviços e pagamentos deste cliente.")) return;
    try {
        await fetch(`${API_URL}/clients/${id}`, { method: 'DELETE' });
        renderClients();
    } catch (e) {
        alert("Erro ao deletar: " + e);
    }
}

async function deleteService(id) {
    if (!confirm("Tem certeza que deseja apagar este serviço?")) return;
    try {
        await fetch(`${API_URL}/services/${id}`, { method: 'DELETE' });
        renderServices();
    } catch (e) {
        alert("Erro ao deletar: " + e);
    }
}

function editClient(client) {
    editingClientId = client.id;
    openClientModal(client);
}

// --- SERVICES ---
async function renderServices() {
    const services = await fetch(`${API_URL}/services`).then(r => r.json());

    contentArea.innerHTML = `
        <div class="list-container">
            <div class="action-bar">
                <h3>Histórico de Serviços</h3>
                <button class="btn-primary" onclick="openServiceModal()">
                    <i class="fa-solid fa-plus"></i> Novo Serviço
                </button>
            </div>
            ${renderServicesTable(services)}
        </div>
    `;
}

function renderServicesTable(services) {
    return `
        <table>
            <thead>
                <tr>
                    <th>Cliente</th>
                    <th>Descrição</th>
                    <th>Prazo</th>
                    <th>Valor</th>
                    <th>Status</th>
                    <th>Ações</th>
                </tr>
            </thead>
            <tbody>
                ${services.map(s => `
                    <tr>
                        <td>${s.client_name}</td>
                        <td>${s.description}</td>
                        <td>${s.deadline_date || '-'}</td>
                        <td>R$ ${s.price}</td>
                        <td><span class="status-badge status-${s.status.toLowerCase()}">${s.status}</span></td>
                        <td>
                            <button class="btn-sm" onclick='editService(${JSON.stringify(s)})'><i class="fa-solid fa-pen"></i></button>
                            ${s.status !== 'Concluido' ? `<button class="btn-sm" onclick="updateStatus(${s.id}, 'Concluido')"><i class="fa-solid fa-check"></i></button>` : ''}
                            <button class="btn-sm btn-danger" onclick="deleteService(${s.id})"><i class="fa-solid fa-trash"></i></button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// --- FINANCIAL ---
async function renderFinancial() {
    const payments = await fetch(`${API_URL}/payments`).then(r => r.json());
    const total = payments.reduce((acc, p) => acc + p.amount, 0);

    contentArea.innerHTML = `
        <div class="dashboard-grid">
            <div class="card stat-card">
                <h3>Total Recebido</h3>
                <div class="value">R$ ${total.toFixed(2)}</div>
            </div>
        </div>
        
         <div class="list-container">
            <h3>Histórico de Pagamentos</h3>
            <table>
                <thead>
                    <tr>
                        <th>Data</th>
                        <th>Cliente</th>
                        <th>Serviço</th>
                        <th>Valor</th>
                        <th>Nota</th>
                    </tr>
                </thead>
                <tbody>
                     ${payments.map(p => `
                        <tr>
                            <td>${p.date || '-'}</td>
                            <td>${p.client_name}</td>
                            <td>${p.service_description}</td>
                            <td>R$ ${p.amount}</td>
                             <td>${p.notes || '-'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
         </div>
    `;
}

// --- MODALS ---
function openModal(content) {
    modalBody.innerHTML = content;
    modalContainer.classList.remove('hidden');
}

closeModalBtn.addEventListener('click', () => {
    modalContainer.classList.add('hidden');
});

// Client Modal
function openClientModal(client = null) {
    editingClientId = client ? client.id : null;
    openModal(`
        <h2>${client ? 'Editar Cliente' : 'Novo Cliente'}</h2>
        <form onsubmit="submitClient(event)">
            <div class="form-group">
                <label>Nome</label>
                <input type="text" name="name" required value="${client ? client.name : ''}">
            </div>
            <div class="form-group">
                <label>Telefone</label>
                <input type="text" name="phone" value="${client ? client.phone : ''}">
            </div>
            <div class="form-group">
                <label>Endereço (Opcional)</label>
                <input type="text" name="address" value="${client && client.address ? client.address : ''}">
            </div>
             <div class="form-group">
                <label>Aniversário</label>
                <input type="date" name="birthday" value="${client && client.birthday ? client.birthday : ''}">
            </div>
            <button type="submit" class="btn-primary">${client ? 'Atualizar' : 'Salvar'}</button>
        </form>
    `);
}

async function submitClient(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());

    const method = editingClientId ? 'PUT' : 'POST';
    const url = editingClientId ? `${API_URL}/clients/${editingClientId}` : `${API_URL}/clients`;

    try {
        await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        modalContainer.classList.add('hidden');
        renderClients();
    } catch (error) {
        alert('Erro ao salvar cliente');
    }
}

// Service Modal (Added for full CRUD)
async function openServiceModal(service = null) {
    editingServiceId = service ? service.id : null;
    // We need clients for the dropdown
    const clients = await fetch(`${API_URL}/clients`).then(r => r.json());

    openModal(`
        <h2>${service ? 'Editar Serviço' : 'Novo Serviço'}</h2>
        <form onsubmit="submitService(event)">
            <div class="form-group">
                <label>Cliente</label>
                <select name="client_id" required>
                    ${clients.map(c => `<option value="${c.id}" ${service && service.client_id == c.id ? 'selected' : ''}>${c.name}</option>`).join('')}
                </select>
            </div>
            <div class="form-group">
                <label>Descrição</label>
                <input type="text" name="description" required value="${service ? service.description : ''}">
            </div>
            <div class="form-group">
                <label>Valor (R$)</label>
                <input type="number" step="0.01" name="price" required value="${service ? service.price : ''}">
            </div>
             <div class="form-group">
                <label>Prazo</label>
                <input type="date" name="deadline_date" value="${service && service.deadline_date ? service.deadline_date : ''}">
            </div>
            <button type="submit" class="btn-primary">${service ? 'Atualizar' : 'Salvar'}</button>
        </form>
    `);
}

// Edit Service Helper
function editService(service) {
    openServiceModal(service);
}

// Updated submitService to handle Edit/Create
async function submitService(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());

    const method = editingServiceId ? 'PUT' : 'POST';
    const url = editingServiceId ? `${API_URL}/services/${editingServiceId}` : `${API_URL}/services`;

    try {
        await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        modalContainer.classList.add('hidden');
        renderServices();
    } catch (error) {
        alert('Erro ao salvar serviço');
    }
}



async function updateStatus(id, status) {
    await fetch(`${API_URL}/services/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status })
    });
    renderPage();
}
