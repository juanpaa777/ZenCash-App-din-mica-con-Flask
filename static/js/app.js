// ── STATE ──
let allTransactions = [];
let lineChart = null;
let donutChart = null;
let currentFilter = 'all';

// ── THEME ──
function toggleTheme() {
    const html = document.documentElement;
    const current = html.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    updateChartTheme();
}

const savedTheme = localStorage.getItem('theme') || 'dark';
document.documentElement.setAttribute('data-theme', savedTheme);

// ── NAVIGATION ──
function showSection(sectionId, el) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.getElementById('section-' + sectionId).classList.add('active');
    if (el) el.classList.add('active');
    if (sectionId === 'dashboard') loadDashboard();
    if (sectionId === 'transactions') loadAllTransactions();
    if (sectionId === 'music') {
        // Auto-select focus mood when music section opens
        if (!currentPlaylist) {
            selectMood('focus', document.querySelector('[data-mood="focus"]'));
        }
    }
    if (sectionId === 'news') {
        // Auto-load news when news section opens
        loadNews();
    }
}

// ── CATEGORY ICONS ──
const categoryIcons = {
    'Comida': '🍔', 'Transporte': '🚗', 'Renta': '🏠', 'Entretenimiento': '🎬',
    'Salud': '🏥', 'Educación': '📚', 'Ropa': '👕', 'Servicios': '💡',
    'Salario': '💼', 'Freelance': '💻', 'Inversiones': '📈', 'Regalo': '🎁', 'Otros': '📦'
};

function getCategoryIcon(category) {
    return categoryIcons[category] || '💰';
}

// ── FORMAT ──
function formatCurrency(amount) {
    return '$' + parseFloat(amount).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function formatDate(dateStr) {
    const date = new Date(dateStr + 'T00:00:00');
    return date.toLocaleDateString('es-MX', { month: 'short', day: 'numeric' });
}

// ── DASHBOARD ──
async function loadDashboard() {
    await Promise.all([loadStats(), loadTransactions()]);
}

async function loadStats() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();
        
        document.getElementById('stat-balance').textContent = formatCurrency(data.balance);
        document.getElementById('stat-income').textContent = formatCurrency(data.total_income);
        document.getElementById('stat-expenses').textContent = formatCurrency(data.total_expenses);

        const balanceEl = document.getElementById('stat-balance');
        balanceEl.style.color = data.balance >= 0 ? '' : 'var(--red)';
        
        renderLineChart(data.seven_days);
        renderDonutChart(data.expense_categories);
    } catch (err) {
        console.error('Error loading stats:', err);
    }
}

async function loadTransactions() {
    try {
        const res = await fetch('/api/transactions');
        allTransactions = await res.json();
        renderRecentTransactions();
    } catch (err) {
        console.error('Error loading transactions:', err);
    }
}

function renderRecentTransactions() {
    const container = document.getElementById('recent-transactions');
    const recent = allTransactions.slice(0, 6);
    renderTransactionList(container, recent);
}

function renderTransactionList(container, transactions) {
    if (!transactions || transactions.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div style="font-size:32px">💸</div>
                <p>No hay transacciones aún.<br>Usa el Chat IA para registrar una.</p>
            </div>`;
        return;
    }
    
    container.innerHTML = transactions.map(tx => `
        <div class="tx-item" id="tx-${tx.id}">
            <div class="tx-icon ${tx.type}">
                <span class="cat-emoji">${getCategoryIcon(tx.category)}</span>
            </div>
            <div class="tx-info">
                <div class="tx-desc">${tx.description}</div>
                <div class="tx-meta">${tx.category} · ${formatDate(tx.date)}</div>
            </div>
            <div class="tx-amount ${tx.type}">
                ${tx.type === 'income' ? '+' : '-'}${formatCurrency(tx.amount)}
            </div>
            <button class="tx-delete" onclick="deleteTransaction(${tx.id})" title="Eliminar">✕</button>
        </div>
    `).join('');
}

// ── CHARTS ──
function getChartColors() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
        grid: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)',
        text: isDark ? '#888899' : '#5a5a7a',
    };
}

function renderLineChart(data) {
    const ctx = document.getElementById('lineChart').getContext('2d');
    const colors = getChartColors();
    
    if (lineChart) lineChart.destroy();
    
    lineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => {
                const parts = d.date.split('-');
                return new Date(parseInt(parts[0]), parseInt(parts[1])-1, parseInt(parts[2])).toLocaleDateString('es-MX', { weekday: 'short', day: 'numeric' });
            }),
            datasets: [
                {
                    label: 'Ingresos',
                    data: data.map(d => d.income),
                    borderColor: '#3ecf8e',
                    backgroundColor: 'rgba(62,207,142,0.08)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#3ecf8e',
                    pointRadius: 4,
                    pointHoverRadius: 6,
                },
                {
                    label: 'Gastos',
                    data: data.map(d => d.expense),
                    borderColor: '#f87171',
                    backgroundColor: 'rgba(248,113,113,0.06)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#f87171',
                    pointRadius: 4,
                    pointHoverRadius: 6,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: colors.text, font: { family: 'DM Sans', size: 12 }, boxWidth: 10, usePointStyle: true }
                },
                tooltip: {
                    callbacks: {
                        label: ctx => ` ${ctx.dataset.label}: $${ctx.parsed.y.toFixed(2)}`
                    }
                }
            },
            scales: {
                x: { grid: { color: colors.grid }, ticks: { color: colors.text, font: { size: 11 } } },
                y: { grid: { color: colors.grid }, ticks: { color: colors.text, font: { size: 11 }, callback: v => '$' + v } }
            }
        }
    });
}

function renderDonutChart(categories) {
    const ctx = document.getElementById('donutChart').getContext('2d');
    const colors = getChartColors();
    
    if (donutChart) donutChart.destroy();
    
    if (!categories || categories.length === 0) {
        donutChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Sin datos'],
                datasets: [{ data: [1], backgroundColor: ['rgba(255,255,255,0.05)'], borderWidth: 0 }]
            },
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
        });
        return;
    }
    
    const palette = ['#7c6af7', '#3ecf8e', '#f87171', '#fbbf24', '#60a5fa', '#a78bfa', '#34d399', '#f472b6'];
    
    donutChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categories.map(c => c.category),
            datasets: [{
                data: categories.map(c => c.total),
                backgroundColor: palette.slice(0, categories.length),
                borderWidth: 0,
                hoverOffset: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '68%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: colors.text, font: { family: 'DM Sans', size: 11 }, boxWidth: 10, usePointStyle: true, padding: 12 }
                },
                tooltip: {
                    callbacks: {
                        label: ctx => ` ${ctx.label}: $${ctx.raw.toFixed(2)}`
                    }
                }
            }
        }
    });
}

function updateChartTheme() {
    loadStats();
}

// ── TRANSACTIONS PAGE ──
async function loadAllTransactions() {
    try {
        const res = await fetch('/api/transactions');
        allTransactions = await res.json();
        renderFilteredTransactions();
    } catch (err) {
        console.error('Error:', err);
    }
}

function filterTransactions(type, el) {
    currentFilter = type;
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    el.classList.add('active');
    renderFilteredTransactions();
}

function renderFilteredTransactions() {
    const container = document.getElementById('all-transactions');
    const filtered = currentFilter === 'all' 
        ? allTransactions 
        : allTransactions.filter(t => t.type === currentFilter);
    renderTransactionList(container, filtered);
}

async function deleteTransaction(id) {
    if (!confirm('¿Eliminar esta transacción?')) return;
    try {
        await fetch('/api/transactions/' + id, { method: 'DELETE' });
        allTransactions = allTransactions.filter(t => t.id !== id);
        const el = document.getElementById('tx-' + id);
        if (el) { el.style.opacity = '0'; el.style.transform = 'translateX(20px)'; el.style.transition = '0.2s'; setTimeout(() => el.remove(), 200); }
        loadStats();
    } catch (err) {
        console.error('Error:', err);
    }
}

// ── CHAT ──
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    if (!message) return;
    
    addMessage('user', message);
    input.value = '';
    input.style.height = 'auto';
    
    const btn = document.getElementById('send-btn');
    btn.disabled = true;
    
    // Typing indicator
    const typingId = addTyping();
    
    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });
        const data = await res.json();
        
        removeTyping(typingId);
        addMessage('ai', data.response, data.transaction);
        
        if (data.transaction) {
            loadStats();
            allTransactions = [];
        }
    } catch (err) {
        removeTyping(typingId);
        addMessage('ai', 'Error de conexión. Por favor intenta de nuevo.');
    }
    
    btn.disabled = false;
    input.focus();
}

function addMessage(role, text, transaction = null) {
    const container = document.getElementById('chat-messages');
    const welcome = container.querySelector('.chat-welcome');
    if (welcome) welcome.remove();
    
    const msgEl = document.createElement('div');
    msgEl.className = `msg ${role}`;
    
    const avatar = role === 'ai' ? '✦' : 'Tú';
    let txHtml = '';
    
    if (transaction) {
        const isIncome = transaction.type === 'income';
        txHtml = `<div class="tx-notification ${transaction.type}">
            ${isIncome ? '↑ Ingreso registrado' : '↓ Gasto registrado'}: ${formatCurrency(transaction.amount)} — ${transaction.category}
        </div>`;
    }
    
    msgEl.innerHTML = `
        <div class="msg-avatar">${avatar}</div>
        <div>
            <div class="msg-bubble">${escapeHtml(text)}${txHtml}</div>
        </div>
    `;
    
    container.appendChild(msgEl);
    container.scrollTop = container.scrollHeight;
}

function addTyping() {
    const container = document.getElementById('chat-messages');
    const id = 'typing-' + Date.now();
    const el = document.createElement('div');
    el.className = 'msg ai';
    el.id = id;
    el.innerHTML = `
        <div class="msg-avatar">✦</div>
        <div class="msg-bubble">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>`;
    container.appendChild(el);
    container.scrollTop = container.scrollHeight;
    return id;
}

function removeTyping(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function handleChatKey(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
}

function autoResize(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

function sendExample(el) {
    const text = el.textContent.replace(/['"]/g, '');
    document.getElementById('chat-input').value = text;
    sendMessage();
}

function escapeHtml(text) {
    return text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');
}

// ── MUSIC FUNCTIONS ──
let currentMood = 'focus';
let currentPlaylist = null;

function selectMood(mood, el) {
    currentMood = mood;
    
    // Update UI
    document.querySelectorAll('.mood-btn').forEach(btn => btn.classList.remove('active'));
    el.classList.add('active');
    
    // Show loading
    document.getElementById('playlist-info').style.display = 'none';
    document.getElementById('playlist-details').style.display = 'none';
    document.getElementById('music-loading').style.display = 'block';
    
    // Fetch playlist
    fetch(`/api/music/focus?mood=${mood}`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('music-loading').style.display = 'none';
            
            if (data.error) {
                document.getElementById('playlist-info').style.display = 'block';
                document.getElementById('playlist-details').style.display = 'none';
                return;
            }
            
            currentPlaylist = data;
            displayPlaylist(data);
        })
        .catch(error => {
            console.error('Error fetching playlist:', error);
            document.getElementById('music-loading').style.display = 'none';
            document.getElementById('playlist-info').style.display = 'block';
        });
}

function displayPlaylist(playlist) {
    document.getElementById('playlist-info').style.display = 'none';
    document.getElementById('playlist-details').style.display = 'block';
    
    // Update playlist info
    document.getElementById('playlist-name').textContent = playlist.name;
    document.getElementById('playlist-description').textContent = playlist.description || 'Playlist perfecta para tu sesión de enfoque';
    document.getElementById('playlist-tracks').textContent = `${playlist.tracks} canciones`;
    document.getElementById('playlist-duration').textContent = `${Math.ceil(playlist.tracks * 3.5 / 60)} min`;
    
    // Update image
    const img = document.getElementById('playlist-image');
    if (playlist.image) {
        img.src = playlist.image;
        img.style.display = 'block';
    } else {
        img.style.display = 'none';
    }
}

function openPlaylist() {
    if (currentPlaylist && currentPlaylist.url) {
        window.open(currentPlaylist.url, '_blank');
    }
}

function refreshPlaylist() {
    selectMood(currentMood, document.querySelector(`[data-mood="${currentMood}"]`));
}

function copyPlaylistLink() {
    if (currentPlaylist && currentPlaylist.url) {
        navigator.clipboard.writeText(currentPlaylist.url)
            .then(() => {
                // Show feedback
                const btn = event.target.closest('button');
                const originalText = btn.innerHTML;
                btn.innerHTML = `
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M20 6L9 17l-5-5"/>
                        <path d="M16 10h4M4 12h4"/>
                    </svg>
                    ¡Copiado!
                `;
                btn.style.background = 'var(--green)';
                
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.style.background = '';
                }, 2000);
            })
            .catch(err => {
                console.error('Error al copiar:', err);
            });
    }
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span>${message}</span>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// ── NEWS FUNCTIONS ──
function loadNews() {
    console.log('Cargando noticias...');
    document.getElementById('news-loading').style.display = 'block';
    document.getElementById('news-content').style.display = 'none';
    
    fetch('/api/news/financial')
        .then(response => {
            console.log('Respuesta recibida:', response);
            return response.json();
        })
        .then(data => {
            console.log('Datos procesados:', data);
            document.getElementById('news-loading').style.display = 'none';
            document.getElementById('news-content').style.display = 'grid';
            
            // Load business news
            const businessNews = data.business_news || [];
            console.log('Business news:', businessNews);
            const businessContainer = document.getElementById('business-news');
            document.getElementById('business-count').textContent = `${businessNews.length} artículos`;
            
            businessContainer.innerHTML = businessNews.map(news => createNewsItem(news)).join('');
            
            // Load crypto news
            const cryptoNews = data.crypto_news || [];
            console.log('Crypto news:', cryptoNews);
            const cryptoContainer = document.getElementById('crypto-news');
            document.getElementById('crypto-count').textContent = `${cryptoNews.length} artículos`;
            
            cryptoContainer.innerHTML = cryptoNews.map(news => createNewsItem(news)).join('');
        })
        .catch(error => {
            console.error('Error loading news:', error);
            document.getElementById('news-loading').style.display = 'none';
            showNotification('Error al cargar noticias', 'error');
        });
}

function createNewsItem(news) {
    const date = new Date(news.publishedAt).toLocaleDateString('es-MX', { 
        month: 'short', 
        day: 'numeric' 
    });
    
    return `
        <div class="news-item" onclick="openNews('${news.url}')">
            <h4 class="news-item-title">${escapeHtml(news.title)}</h4>
            <div class="news-item-meta">
                <span class="news-source">${escapeHtml(news.source)}</span>
                <span class="news-date">${date}</span>
            </div>
        </div>
    `;
}

function openNews(url) {
    window.open(url, '_blank');
}

function refreshNews() {
    loadNews();
    showNotification('Noticias actualizadas', 'success');
}

// ── INIT ──
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});
