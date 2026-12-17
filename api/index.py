import os
from groq import Groq
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI()

MODEL = "openai/gpt-oss-120b"

HTML = r"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CodePilot AI — asystent programisty</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2222%22 fill=%22%2310a37f%22/><path d=%22M50 18 L78 34 V66 L50 82 L22 66 V34 Z%22 fill=%22none%22 stroke=%22white%22 stroke-width=%226%22/><circle cx=%2250%22 cy=%2250%22 r=%228%22 fill=%22white%22/></svg>">
<style>
:root{--bg:#212121;--sidebar:#171717;--panel:#2f2f2f;--text:#ececec;--muted:#9b9b9b;--accent:#10a37f;--border:#383838;--code-bg:#0d0d0d;}
body.light{--bg:#f7f7f8;--sidebar:#ffffff;--panel:#ffffff;--text:#1a1a1a;--muted:#6b6b6b;--accent:#10a37f;--border:#e2e2e2;--code-bg:#f0f0f0;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);height:100vh;display:flex;overflow:hidden}
.hidden{display:none!important}

/* LOGIN */
.login-screen{position:fixed;inset:0;background:var(--bg);display:flex;align-items:center;justify-content:center;z-index:100}
.login-card{background:var(--sidebar);border:1px solid var(--border);border-radius:18px;padding:32px;width:min(400px,92vw);text-align:center}
.login-logo{width:64px;height:64px;margin:0 auto 14px;border-radius:16px;background:var(--accent);display:flex;align-items:center;justify-content:center}
.login-card h2{font-size:1.3rem;margin-bottom:6px}
.login-card p{font-size:.85rem;color:var(--muted);margin-bottom:22px}
.auth-btn{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;padding:11px;border-radius:10px;border:1px solid var(--border);background:transparent;color:var(--text);font-size:.9rem;cursor:pointer;margin-bottom:10px}
.auth-btn:hover{background:var(--panel)}
.auth-btn svg{width:18px;height:18px}
.divider{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:.75rem;margin:14px 0}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--border)}
.email-input{width:100%;padding:11px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:.9rem;margin-bottom:10px;outline:none}
.login-note{font-size:.72rem;color:var(--muted);margin-top:14px;line-height:1.4}

/* APP */
.sidebar{width:270px;background:var(--sidebar);display:flex;flex-direction:column;padding:12px;border-right:1px solid var(--border);gap:8px}
.brand{display:flex;align-items:center;gap:10px;padding:6px 4px}
.brand-mark{width:34px;height:34px;border-radius:10px;background:var(--accent);display:flex;align-items:center;justify-content:center;flex-shrink:0}
.brand-text h1{font-size:.95rem;font-weight:700;line-height:1.1}
.brand-text span{font-size:.68rem;color:var(--muted)}
.new-chat{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px;border-radius:8px;cursor:pointer;text-align:left;font-size:.9rem}
.new-chat:hover{background:var(--panel)}
.label{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-top:8px;padding-left:4px}
.ctx-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px;border-radius:8px;cursor:pointer;font-size:.88rem;text-align:left}
.ctx-btn:hover{background:var(--panel)}
.history-wrap{overflow-y:auto;max-height:200px;display:flex;flex-direction:column;gap:2px}
.history-item{display:flex;align-items:center;justify-content:space-between;padding:8px 10px;border-radius:6px;font-size:.83rem;color:var(--muted);cursor:pointer;gap:6px}
.history-item:hover{background:var(--panel);color:var(--text)}
.history-title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.history-del{background:transparent;border:none;color:var(--muted);cursor:pointer;font-size:.9rem;padding:2px 5px;border-radius:4px}
.history-del:hover{color:#f87171}
.side-footer{margin-top:auto;display:flex;flex-direction:column;gap:8px}
.user-chip{display:flex;align-items:center;gap:8px;padding:8px;border-radius:8px;background:var(--panel);font-size:.8rem}
.user-chip .dot{width:24px;height:24px;border-radius:50%;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-size:.75rem;font-weight:600}
.lang-select{background:var(--panel);border:1px solid var(--border);color:var(--text);padding:8px;border-radius:8px;font-size:.85rem;cursor:pointer;color-scheme:dark}
body.light .lang-select{color-scheme:light}
.lang-select option{background:var(--panel);color:var(--text)}
.theme-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px;border-radius:8px;cursor:pointer;font-size:.85rem}

.main{flex:1;display:flex;flex-direction:column;max-width:920px;margin:0 auto;width:100%}
#chat{flex:1;overflow-y:auto;padding:24px 16px;display:flex;flex-direction:column;gap:20px}
.msg-row{display:flex;gap:14px;align-items:flex-start}
.msg-row.user{justify-content:flex-end}
.avatar{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.95rem;flex-shrink:0}
.avatar.bot{background:var(--accent);color:#fff}
.avatar.user{background:#5e5e5e;color:#fff}
.bubble{max-width:78%;padding:10px 14px;border-radius:14px;line-height:1.6;font-size:.95rem;white-space:pre-wrap;word-wrap:break-word}
.msg-row.user .bubble{background:var(--panel);border-bottom-right-radius:4px}
.msg-row.bot .bubble{background:transparent;padding-left:0}
.bubble code{background:var(--code-bg);padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;font-size:.88rem}
.code-block{position:relative;background:var(--code-bg);border:1px solid var(--border);border-radius:10px;margin:10px 0;overflow:hidden}
.code-block pre{padding:12px 14px;overflow-x:auto;font-family:ui-monospace,monospace;font-size:.85rem;line-height:1.5}
.code-actions{position:absolute;top:6px;right:6px;display:flex;gap:4px}
.code-btn{background:var(--panel);border:1px solid var(--border);color:var(--muted);padding:4px 8px;font-size:.72rem;border-radius:6px;cursor:pointer}
.code-btn:hover{color:var(--text)}
.typing{color:var(--muted);font-style:italic}
.input-wrap{padding:12px 16px 20px}
.form{background:var(--panel);border:1px solid var(--border);border-radius:16px;display:flex;align-items:center;padding:8px 8px 8px 12px;gap:8px}
.form input{flex:1;min-width:150px;background:transparent;border:none;color:var(--text);font-size:.95rem;outline:none;padding:6px 0}
.mode-pills{display:flex;gap:4px}
.pill{background:transparent;border:1px solid var(--border);color:var(--muted);padding:5px 10px;border-radius:14px;cursor:pointer;font-size:.78rem}
.pill.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.send-btn{background:var(--accent);border:none;color:#fff;width:34px;height:34px;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:1rem}
.send-btn:disabled{opacity:.4;cursor:not-allowed}
.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:50}
.modal-backdrop.open{display:flex}
.modal{background:var(--sidebar);border:1px solid var(--border);border-radius:14px;padding:20px;width:min(520px,92vw);max-height:85vh;overflow-y:auto}
.modal h2{font-size:1rem;margin-bottom:6px}
.modal .hint{font-size:.8rem;color:var(--muted);margin-bottom:14px;line-height:1.4}
.modal label{display:block;font-size:.8rem;color:var(--muted);margin:10px 0 4px}
.modal input,.modal textarea{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:8px;font-size:.88rem;font-family:inherit;outline:none}
.modal textarea{min-height:90px;resize:vertical}
.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:16px}
.btn-secondary{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 14px;border-radius:8px;cursor:pointer}
.btn-primary{background:var(--accent);border:none;color:#fff;padding:8px 14px;border-radius:8px;cursor:pointer;font-weight:600}
@media (max-width:760px){.sidebar{display:none}.bubble{max-width:90%}}
</style>
</head>
<body>

<!-- LOGIN SCREEN -->
<div class="login-screen" id="login-screen">
  <div class="login-card">
    <div class="login-logo">
      <svg width="36" height="36" viewBox="0 0 100 100"><path d="M50 18 L78 34 V66 L50 82 L22 66 V34 Z" fill="none" stroke="white" stroke-width="6"/><circle cx="50" cy="50" r="8" fill="white"/></svg>
    </div>
    <h2>CodePilot AI</h2>
    <p>Asystent programisty, który mówi prawdę o tym, czego nie wie.</p>

    <button class="auth-btn" id="auth-google">
      <svg viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.76h3.56c2.08-1.92 3.28-4.74 3.28-8.09z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.56-2.76c-.98.66-2.23 1.06-3.72 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23z"/><path fill="#FBBC05" d="M5.84 14.11A6.6 6.6 0 0 1 5.5 12c0-.73.13-1.44.34-2.11V7.05H2.18A11 11 0 0 0 1 12c0 1.77.42 3.45 1.18 4.95l3.66-2.84z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1A11 11 0 0 0 2.18 7.05l3.66 2.84C6.71 7.31 9.14 5.38 12 5.38z"/></svg>
      Kontynuuj z Google
    </button>

    <button class="auth-btn" id="auth-github">
      <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5A11.5 11.5 0 0 0 .5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2c-3.2.7-3.87-1.54-3.87-1.54-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.25.73-1.54-2.55-.29-5.23-1.28-5.23-5.68 0-1.26.45-2.29 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.79 0c2.21-1.49 3.18-1.18 3.18-1.18.63 1.59.23 2.76.11 3.05.74.8 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.67.41.35.78 1.05.78 2.12v3.14c0 .31.21.68.8.56A11.5 11.5 0 0 0 23.5 12 11.5 11.5 0 0 0 12 .5z"/></svg>
      Kontynuuj z GitHub
    </button>

    <div class="divider">lub e-mailem</div>
    <input class="email-input" id="auth-email" placeholder="twoj@email.com" type="email">
    <button class="auth-btn" id="auth-email-btn">Wejdź z e-mailem</button>

    <p class="login-note">Demo logowanie — dane zapisują się tylko lokalnie w przeglądarce. Prawdziwe OAuth (Google/GitHub) dodamy po podpięciu domeny i kluczy.</p>
  </div>
</div>

<!-- APP -->
<aside class="sidebar hidden" id="sidebar">
  <div class="brand">
    <div class="brand-mark">
      <svg width="20" height="20" viewBox="0 0 100 100"><path d="M50 18 L78 34 V66 L50 82 L22 66 V34 Z" fill="none" stroke="white" stroke-width="7"/><circle cx="50" cy="50" r="9" fill="white"/></svg>
    </div>
    <div class="brand-text">
      <h1>CodePilot AI</h1>
      <span>asystent programisty</span>
    </div>
  </div>

  <button class="new-chat" id="clear" type="button">＋ Nowy czat</button>

  <div class="label">Historia</div>
  <div class="history-wrap" id="history-list"></div>

  <div class="label">Kontekst projektu</div>
  <button class="ctx-btn" id="open-context" type="button">⚙️ Mój projekt</button>

  <div class="side-footer">
    <div class="user-chip">
      <div class="dot" id="user-dot">?</div>
      <span id="user-name">Gość</span>
    </div>
    <select class="lang-select" id="lang">
      <option value="pl">🇵🇱 Polski</option>
      <option value="en">🇬🇧 English</option>
      <option value="de">🇩🇪 Deutsch</option>
      <option value="es">🇪🇸 Español</option>
    </select>
    <button class="theme-btn" id="theme-toggle" type="button">☀️ Jasny motyw</button>
    <button class="theme-btn" id="logout" type="button">↩ Wyloguj</button>
  </div>
</aside>

<main class="main hidden" id="main">
  <div id="chat"></div>
  <div class="input-wrap">
    <form class="form" id="form">
      <input id="input" placeholder="Napisz wiadomość... (Shift+Enter = nowa linia)" autocomplete="off">
      <div class="mode-pills">
        <button class="pill active" id="pill-code" type="button">Kod</button>
        <button class="pill" id="pill-mentor" type="button">Mentor</button>
      </div>
      <button class="send-btn" id="send" type="submit">➤</button>
    </form>
  </div>
</main>

<div class="modal-backdrop" id="ctx-modal">
  <div class="modal">
    <h2>Kontekst projektu</h2>
    <p class="hint">Podaj informacje o swoim projekcie — AI będzie je znać przy każdej odpowiedzi. Wszystko zapisuje się lokalnie w Twojej przeglądarce.</p>
    <label>Język / wersja</label>
    <input id="ctx-lang" placeholder="np. Python 3.12, FastAPI">
    <label>Frameworki / biblioteki</label>
    <input id="ctx-stack" placeholder="np. React, Tailwind, PostgreSQL">
    <label>Konwencje / preferencje</label>
    <textarea id="ctx-rules" placeholder="np. używam type hints, PEP8, bez zbędnych komentarzy"></textarea>
    <div class="modal-actions">
      <button class="btn-secondary" id="ctx-cancel" type="button">Anuluj</button>
      <button class="btn-primary" id="ctx-save" type="button">Zapisz</button>
    </div>
  </div>
</div>

<script>
// --- ELEMENTY ---
const loginScreen = document.getElementById('login-screen');
const sidebar = document.getElementById('sidebar');
const main = document.getElementById('main');
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');
const send = document.getElementById('send');
const lang = document.getElementById('lang');
const clearBtn = document.getElementById('clear');
const pillCode = document.getElementById('pill-code');
const pillMentor = document.getElementById('pill-mentor');
const openCtx = document.getElementById('open-context');
const ctxModal = document.getElementById('ctx-modal');
const ctxLang = document.getElementById('ctx-lang');
const ctxStack = document.getElementById('ctx-stack');
const ctxRules = document.getElementById('ctx-rules');
const ctxSave = document.getElementById('ctx-save');
const ctxCancel = document.getElementById('ctx-cancel');
const historyList = document.getElementById('history-list');
const userDot = document.getElementById('user-dot');
const userName = document.getElementById('user-name');
const themeToggle = document.getElementById('theme-toggle');
const logoutBtn = document.getElementById('logout');

// --- STAN ---
let user = JSON.parse(localStorage.getItem('acc_user') || 'null');
let history = [];
let mode = localStorage.getItem('acc_mode') || 'code';
let projectCtx = JSON.parse(localStorage.getItem('acc_ctx') || '{"lang":"","stack":"","rules":""}');
let sessions = JSON.parse(localStorage.getItem('acc_sessions') || '[]');

// --- LOGIN ---
function loginAs(name, provider){
  user = { name, provider };
  localStorage.setItem('acc_user', JSON.stringify(user));
  showApp();
}

document.getElementById('auth-google').addEventListener('click', () => loginAs('Użytkownik Google', 'google'));
document.getElementById('auth-github').addEventListener('click', () => loginAs('Użytkownik GitHub', 'github'));
document.getElementById('auth-email-btn').addEventListener('click', () => {
  const val = document.getElementById('auth-email').value.trim();
  if (!val) return;
  loginAs(val.split('@')[0] || 'Użytkownik', 'email');
});

logoutBtn.addEventListener('click', () => {
  user = null;
  localStorage.removeItem('acc_user');
  loginScreen.classList.remove('hidden');
  sidebar.classList.add('hidden');
  main.classList.add('hidden');
});

function showApp(){
  loginScreen.classList.add('hidden');
  sidebar.classList.remove('hidden');
  main.classList.remove('hidden');
  userDot.textContent = (user.name || '?')[0].toUpperCase();
  userName.textContent = user.name;
  if (user.provider === 'google') userDot.style.background = '#4285F4';
  else if (user.provider === 'github') userDot.style.background = '#333';
  else userDot.style.background = 'var(--accent)';
}

// --- MOTYW ---
function applyTheme(t){
  document.body.classList.toggle('light', t === 'light');
  themeToggle.textContent = t === 'light' ? '🌙 Ciemny motyw' : '☀️ Jasny motyw';
  localStorage.setItem('acc_theme', t);
}
let theme = localStorage.getItem('acc_theme') || 'dark';
applyTheme(theme);
themeToggle.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark'));

// --- POMOCNICZE ---
function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

function setMode(m){
  mode = m;
  localStorage.setItem('acc_mode', m);
  pillCode.classList.toggle('active', m === 'code');
  pillMentor.classList.toggle('active', m === 'mentor');
}
pillCode.addEventListener('click', () => setMode('code'));
pillMentor.addEventListener('click', () => setMode('mentor'));
setMode(mode);

ctxLang.value = projectCtx.lang || '';
ctxStack.value = projectCtx.stack || '';
ctxRules.value = projectCtx.rules || '';

openCtx.addEventListener('click', () => ctxModal.classList.add('open'));
ctxCancel.addEventListener('click', () => ctxModal.classList.remove('open'));
ctxSave.addEventListener('click', () => {
  projectCtx = { lang: ctxLang.value, stack: ctxStack.value, rules: ctxRules.value };
  localStorage.setItem('acc_ctx', JSON.stringify(projectCtx));
  ctxModal.classList.remove('open');
});

// --- RENDEROWANIE ---
function renderContent(el, text){
  const parts = text.split(/(```[\s\S]*?```)/g);
  el.innerHTML = '';
  for (const part of parts){
    if (part.startsWith('```')){
      const code = part.replace(/^```\w*\n?/, '').replace(/```$/, '');
      const block = document.createElement('div');
      block.className = 'code-block';
      const actions = document.createElement('div');
      actions.className = 'code-actions';

      const copyBtn = document.createElement('button');
      copyBtn.className = 'code-btn';
      copyBtn.textContent = 'Kopiuj';
      copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(code);
        copyBtn.textContent = 'Skopiowano!';
        setTimeout(() => copyBtn.textContent = 'Kopiuj', 1400);
      });

      const cleanBtn = document.createElement('button');
      cleanBtn.className = 'code-btn';
      cleanBtn.textContent = 'Bez komentarzy';
      cleanBtn.addEventListener('click', () => {
        const cleaned = code.split('\n').filter(l => !l.trim().startsWith('#') && !l.trim().startsWith('//')).join('\n');
        navigator.clipboard.writeText(cleaned);
        cleanBtn.textContent = 'Skopiowano!';
        setTimeout(() => cleanBtn.textContent = 'Bez komentarzy', 1400);
      });

      actions.appendChild(copyBtn);
      actions.appendChild(cleanBtn);
      const pre = document.createElement('pre');
      pre.textContent = code;
      block.appendChild(actions);
      block.appendChild(pre);
      el.appendChild(block);
    } else {
      const span = document.createElement('span');
      span.innerHTML = escapeHtml(part).replace(/`([^`]+)`/g, '<code>$1</code>');
      el.appendChild(span);
    }
  }
}

function addRow(text, role){
  const row = document.createElement('div');
  row.className = 'msg-row ' + role;
  const avatar = document.createElement('div');
  avatar.className = 'avatar ' + role;
  avatar.textContent = role === 'bot' ? '⚡' : '👤';
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  if (role === 'bot') renderContent(bubble, text);
  else bubble.textContent = text;
  row.appendChild(avatar);
  row.appendChild(bubble);
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
  return { row, bubble };
}

function renderHistory(){
  historyList.innerHTML = '';
  sessions.slice().reverse().forEach((s, revIdx) => {
    const idx = sessions.length - 1 - revIdx;
    const div = document.createElement('div');
    div.className = 'history-item';
    const title = document.createElement('span');
    title.className = 'history-title';
    title.textContent = s.title || 'Rozmowa';
    title.addEventListener('click', () => {
      history = s.messages || [];
      chat.innerHTML = '';
      history.forEach(m => addRow(m.text, m.role === 'user' ? 'user' : 'bot'));
    });
    const del = document.createElement('button');
    del.className = 'history-del';
    del.textContent = '✕';
    del.title = 'Usuń czat';
    del.addEventListener('click', (e) => {
      e.stopPropagation();
      sessions.splice(idx, 1);
      localStorage.setItem('acc_sessions', JSON.stringify(sessions));
      renderHistory();
    });
    div.appendChild(title);
    div.appendChild(del);
    historyList.appendChild(div);
  });
}
renderHistory();

function saveSession(){
  if (!history.length) return;
  const title = (history[0]?.text || 'Rozmowa').slice(0, 40);
  sessions.push({ title, messages: history.slice(-8), ts: Date.now() });
  if (sessions.length > 15) sessions = sessions.slice(-15);
  localStorage.setItem('acc_sessions', JSON.stringify(sessions));
  renderHistory();
}

clearBtn.addEventListener('click', () => {
  saveSession();
  history = [];
  chat.innerHTML = '';
  input.focus();
});

// --- WYSYŁANIE ---
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const msg = input.value.trim();
  if (!msg) return;

  addRow(msg, 'user');
  input.value = '';
  send.disabled = true;

  const { bubble } = addRow('', 'bot');
  bubble.classList.add('typing');
  bubble.textContent = 'Myślę...';
  let full = '';
  let firstChunk = true;

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: msg,
        lang: lang.value,
        history,
        mode,
        project: projectCtx
      })
    });

    if (!res.ok) {
      const raw = await res.text();
      throw new Error(raw || ('HTTP ' + res.status));
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      if (firstChunk) {
        bubble.classList.remove('typing');
        bubble.textContent = '';
        firstChunk = false;
      }
      full += chunk;
      renderContent(bubble, full);
      chat.scrollTop = chat.scrollHeight;
    }

    history.push({ role: 'user', text: msg });
    history.push({ role: 'bot', text: full });
    if (history.length > 8) history = history.slice(-8);
  } catch (err) {
    bubble.classList.remove('typing');
    bubble.textContent = 'Błąd: ' + err.message;
  } finally {
    send.disabled = false;
    input.focus();
  }
});

// --- START ---
if (user) showApp();
</script>
</body>
</html>"""

LANGS = {
    "pl": "Odpowiadaj po polsku.",
    "en": "Reply in English.",
    "de": "Antworte auf Deutsch.",
    "es": "Responde en español.",
}

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.post("/chat")
async def chat(request: Request):
    try:
        data = await request.json()
        user_msg = (data.get("message") or "").strip()
        lang_code = data.get("lang", "pl")
        history = data.get("history") or []
        mode = data.get("mode", "code")
        project = data.get("project") or {}

        if not user_msg:
            return JSONResponse({"error": "Napisz coś :)"}, status_code=400)

        if not os.getenv("GROQ_API_KEY"):
            return JSONResponse({"error": "Brak GROQ_API_KEY"}, status_code=500)

        lang_instruction = LANGS.get(lang_code, LANGS["pl"])

        ctx_parts = []
        if project.get("lang"): ctx_parts.append(f"Język/wersja: {project['lang']}")
        if project.get("stack"): ctx_parts.append(f"Stack: {project['stack']}")
        if project.get("rules"): ctx_parts.append(f"Konwencje: {project['rules']}")
        ctx_text = "\n".join(ctx_parts)

        if mode == "mentor":
            mode_instruction = (
                "Tryb MENTOR: najpierw krótko wyjaśnij DLACZEGO tak, wskaż 1-2 ryzykowne miejsca, "
                "dopiero potem podaj minimalny kod. Bądź zwięzły."
            )
        else:
            mode_instruction = (
                "Tryb KOD: dawaj konkretny, gotowy kod. Krótko wyjaśnij co robi. "
                "Jeśli nie jesteś pewien, napisz to wprost."
            )

        system = (
            f"Jesteś asystentem programisty. {lang_instruction} {mode_instruction} "
            f"Kod formatuj w blokach ```."
        )
        if ctx_text:
            system += f"\n\nKontekst projektu użytkownika:\n{ctx_text}"

        messages = [{"role": "system", "content": system}]
        for item in history[-6:]:
            role = "user" if item.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": item.get("text", "")})
        messages.append({"role": "user", "content": user_msg})

        def stream():
            try:
                completion = client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    stream=True,
                    temperature=0.7,
                )
                for chunk in completion:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        yield delta
            except Exception as e:
                yield f"\n[Błąd: {e}]"

        return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
