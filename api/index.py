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
<title>Kodra — asystent programisty</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%230f766e'/><path d='M32 10 L50 20 V44 L32 54 L14 44 V20 Z' fill='none' stroke='%23fff' stroke-width='4'/><path d='M25 26 L21 32 L25 38 M39 26 L43 32 L39 38 M35 24 L29 40' fill='none' stroke='%23fff' stroke-width='3.5' stroke-linecap='round'/></svg>">
<style>
:root{--bg:#1a1a1a;--sidebar:#141414;--panel:#262626;--text:#e8e8e8;--muted:#8a8a8a;--accent:#0f766e;--accent-soft:#14b8a6;--border:#303030;--code-bg:#0d0d0d;}
body.light{--bg:#f5f5f4;--sidebar:#ffffff;--panel:#ffffff;--text:#18181b;--muted:#71717a;--accent:#0f766e;--accent-soft:#0d9488;--border:#e4e4e7;--code-bg:#f4f4f5;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);height:100vh;display:flex;overflow:hidden}
.hidden{display:none!important}

/* LOGIN */
.login-screen{position:fixed;inset:0;background:var(--bg);display:flex;align-items:center;justify-content:center;z-index:100}
.login-card{background:var(--sidebar);border:1px solid var(--border);border-radius:20px;padding:36px 32px;width:min(400px,92vw);text-align:center;box-shadow:0 20px 60px rgba(0,0,0,.35)}
.login-mark{width:76px;height:76px;margin:0 auto 16px}
.login-card h2{font-size:1.45rem;font-weight:700;letter-spacing:-.02em;margin-bottom:4px}
.login-card .tagline{font-size:.82rem;color:var(--muted);margin-bottom:24px}
.auth-btn{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;padding:11px;border-radius:10px;border:1px solid var(--border);background:transparent;color:var(--text);font-size:.88rem;font-weight:500;cursor:pointer;margin-bottom:10px;transition:background .15s,border-color .15s}
.auth-btn:hover{background:var(--panel);border-color:var(--accent-soft)}
.auth-btn svg{width:18px;height:18px}
.divider{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:.72rem;margin:16px 0}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--border)}
.email-input{width:100%;padding:11px 12px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:.88rem;margin-bottom:10px;outline:none}
.email-input:focus{border-color:var(--accent-soft)}
.login-note{font-size:.7rem;color:var(--muted);margin-top:16px;line-height:1.45}

/* APP */
.sidebar{width:272px;background:var(--sidebar);display:flex;flex-direction:column;padding:14px 12px;border-right:1px solid var(--border);gap:10px}
.brand{display:flex;align-items:center;gap:10px;padding:4px}
.brand-mark{width:36px;height:36px;flex-shrink:0}
.brand-text h1{font-size:1rem;font-weight:700;letter-spacing:-.01em;line-height:1.15}
.brand-text span{font-size:.66rem;color:var(--muted);letter-spacing:.03em;text-transform:uppercase}
.new-chat{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;text-align:left;font-size:.86rem;font-weight:500;transition:background .15s,border-color .15s}
.new-chat:hover{background:var(--panel);border-color:var(--accent-soft)}
.label{font-size:.68rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-top:8px;padding-left:4px}
.ctx-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;font-size:.84rem;text-align:left;transition:background .15s}
.ctx-btn:hover{background:var(--panel)}
.history-wrap{overflow-y:auto;max-height:190px;display:flex;flex-direction:column;gap:2px}
.history-item{display:flex;align-items:center;justify-content:space-between;padding:7px 9px;border-radius:6px;font-size:.8rem;color:var(--muted);cursor:pointer;gap:6px}
.history-item:hover{background:var(--panel);color:var(--text)}
.history-title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.history-del{background:transparent;border:none;color:var(--muted);cursor:pointer;font-size:.8rem;padding:2px 5px;border-radius:4px}
.history-del:hover{color:#ef4444}
.side-footer{margin-top:auto;display:flex;flex-direction:column;gap:8px}
.user-chip{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:9px;background:var(--panel);font-size:.78rem}
.user-chip .dot{width:24px;height:24px;border-radius:50%;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-size:.7rem;font-weight:600}
.lang-select{background:var(--panel);border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:9px;font-size:.82rem;cursor:pointer;color-scheme:dark}
body.light .lang-select{color-scheme:light}
.lang-select option{background:var(--panel);color:var(--text)}
.theme-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:9px;cursor:pointer;font-size:.8rem;transition:background .15s}
.theme-btn:hover{background:var(--panel)}

.main{flex:1;display:flex;flex-direction:column;max-width:900px;margin:0 auto;width:100%}
#chat{flex:1;overflow-y:auto;padding:28px 18px;display:flex;flex-direction:column;gap:22px}
.msg-row{display:flex;gap:14px;align-items:flex-start}
.msg-row.user{justify-content:flex-end}
.avatar{width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:600;flex-shrink:0}
.avatar.bot{background:var(--accent);color:#fff}
.avatar.user{background:#525252;color:#fff}
.bubble{max-width:78%;padding:10px 14px;border-radius:12px;line-height:1.62;font-size:.93rem;white-space:pre-wrap;word-wrap:break-word}
.msg-row.user .bubble{background:var(--panel);border-bottom-right-radius:4px}
.msg-row.bot .bubble{background:transparent;padding-left:0}
.bubble code{background:var(--code-bg);padding:2px 6px;border-radius:4px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.86rem}
.code-block{position:relative;background:var(--code-bg);border:1px solid var(--border);border-radius:10px;margin:10px 0;overflow:hidden}
.code-block pre{padding:12px 14px;overflow-x:auto;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.84rem;line-height:1.55}
.code-actions{position:absolute;top:6px;right:6px;display:flex;gap:4px}
.code-btn{background:var(--panel);border:1px solid var(--border);color:var(--muted);padding:4px 8px;font-size:.7rem;border-radius:5px;cursor:pointer}
.code-btn:hover{color:var(--text)}
.typing{color:var(--muted);font-style:italic}
.input-wrap{padding:12px 18px 22px}
.form{background:var(--panel);border:1px solid var(--border);border-radius:14px;display:flex;align-items:center;padding:8px 8px 8px 14px;gap:8px}
.form input{flex:1;min-width:150px;background:transparent;border:none;color:var(--text);font-size:.92rem;outline:none;padding:6px 0}
.mode-pills{display:flex;gap:4px}
.pill{background:transparent;border:1px solid var(--border);color:var(--muted);padding:5px 10px;border-radius:12px;cursor:pointer;font-size:.75rem;font-weight:500}
.pill.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.send-btn{background:var(--accent);border:none;color:#fff;width:34px;height:34px;border-radius:9px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:opacity .15s}
.send-btn:disabled{opacity:.4;cursor:not-allowed}
.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:50}
.modal-backdrop.open{display:flex}
.modal{background:var(--sidebar);border:1px solid var(--border);border-radius:14px;padding:22px;width:min(520px,92vw);max-height:85vh;overflow-y:auto}
.modal h2{font-size:.98rem;margin-bottom:6px}
.modal .hint{font-size:.78rem;color:var(--muted);margin-bottom:14px;line-height:1.45}
.modal label{display:block;font-size:.76rem;color:var(--muted);margin:10px 0 4px}
.modal input,.modal textarea{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:8px;font-size:.86rem;font-family:inherit;outline:none}
.modal textarea{min-height:90px;resize:vertical}
.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:16px}
.btn-secondary{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 14px;border-radius:8px;cursor:pointer;font-size:.84rem}
.btn-primary{background:var(--accent);border:none;color:#fff;padding:8px 14px;border-radius:8px;cursor:pointer;font-weight:600;font-size:.84rem}
@media (max-width:760px){.sidebar{display:none}.bubble{max-width:90%}}
</style>
</head>
<body>

<!-- LOGIN -->
<div class="login-screen" id="login-screen">
  <div class="login-card">
    <svg class="login-mark" viewBox="0 0 64 64" fill="none">
      <rect width="64" height="64" rx="16" fill="#0f766e"/>
      <path d="M32 10 L50 20 V44 L32 54 L14 44 V20 Z" stroke="#fff" stroke-width="3.5"/>
      <path d="M25 26 L21 32 L25 38 M39 26 L43 32 L39 38 M35 24 L29 40" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
    </svg>
    <h2>Kodra</h2>
    <p class="tagline">Asystent programisty, który mówi prawdę o tym, czego nie wie.</p>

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
    <button class="auth-btn" id="auth-email-btn">Wejdz z e-mailem</button>

    <p class="login-note">Demo logowanie — dane zapisuja sie tylko lokalnie w przegladarce. Prawdziwe OAuth (Google/GitHub) dodamy po podpieciu domeny i kluczy.</p>
  </div>
</div>

<!-- APP -->
<aside class="sidebar hidden" id="sidebar">
  <div class="brand">
    <svg class="brand-mark" viewBox="0 0 64 64" fill="none">
      <rect width="64" height="64" rx="16" fill="#0f766e"/>
      <path d="M32 10 L50 20 V44 L32 54 L14 44 V20 Z" stroke="#fff" stroke-width="3.5"/>
      <path d="M25 26 L21 32 L25 38 M39 26 L43 32 L39 38 M35 24 L29 40" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
    </svg>
    <div class="brand-text">
      <h1>Kodra</h1>
      <span>asystent programisty</span>
    </div>
  </div>

  <button class="new-chat" id="clear" type="button">Nowy czat</button>

  <div class="label">Historia</div>
  <div class="history-wrap" id="history-list"></div>

  <div class="label">Kontekst projektu</div>
  <button class="ctx-btn" id="open-context" type="button">Moj projekt</button>

  <div class="side-footer">
    <div class="user-chip">
      <div class="dot" id="user-dot">?</div>
      <span id="user-name">Gosc</span>
    </div>
    <select class="lang-select" id="lang">
      <option value="pl">Polski</option>
      <option value="en">English</option>
      <option value="de">Deutsch</option>
      <option value="es">Espanol</option>
    </select>
    <button class="theme-btn" id="theme-toggle" type="button">Jasny motyw</button>
    <button class="theme-btn" id="logout" type="button">Wyloguj</button>
  </div>
</aside>

<main class="main hidden" id="main">
  <div id="chat"></div>
  <div class="input-wrap">
    <form class="form" id="form">
      <input id="input" placeholder="Napisz wiadomosc..." autocomplete="off">
      <div class="mode-pills">
        <button class="pill active" id="pill-code" type="button">Kod</button>
        <button class="pill" id="pill-mentor" type="button">Mentor</button>
      </div>
      <button class="send-btn" id="send" type="submit">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
      </button>
    </form>
  </div>
</main>

<div class="modal-backdrop" id="ctx-modal">
  <div class="modal">
    <h2>Kontekst projektu</h2>
    <p class="hint">Podaj informacje o swoim projekcie — AI bedzie je znac przy kazdej odpowiedzi. Wszystko zapisuje sie lokalnie w Twojej przegladarce.</p>
    <label>Jezyk / wersja</label>
    <input id="ctx-lang" placeholder="np. Python 3.12, FastAPI">
    <label>Frameworki / biblioteki</label>
    <input id="ctx-stack" placeholder="np. React, Tailwind, PostgreSQL">
    <label>Konwencje / preferencje</label>
    <textarea id="ctx-rules" placeholder="np. uzywam type hints, PEP8, bez zbednych komentarzy"></textarea>
    <div class="modal-actions">
      <button class="btn-secondary" id="ctx-cancel" type="button">Anuluj</button>
      <button class="btn-primary" id="ctx-save" type="button">Zapisz</button>
    </div>
  </div>
</div>

<script>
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

let user = JSON.parse(localStorage.getItem('acc_user') || 'null');
let history = [];
let mode = localStorage.getItem('acc_mode') || 'code';
let projectCtx = JSON.parse(localStorage.getItem('acc_ctx') || '{"lang":"","stack":"","rules":""}');
let sessions = JSON.parse(localStorage.getItem('acc_sessions') || '[]');

function loginAs(name, provider){
  user = { name, provider };
  localStorage.setItem('acc_user', JSON.stringify(user));
  showApp();
}

document.getElementById('auth-google').addEventListener('click', () => loginAs('Uzytkownik Google', 'google'));
document.getElementById('auth-github').addEventListener('click', () => loginAs('Uzytkownik GitHub', 'github'));
document.getElementById('auth-email-btn').addEventListener('click', () => {
  const val = document.getElementById('auth-email').value.trim();
  if (!val) return;
  loginAs(val.split('@')[0] || 'Uzytkownik', 'email');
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

function applyTheme(t){
  document.body.classList.toggle('light', t === 'light');
  themeToggle.textContent = t === 'light' ? 'Ciemny motyw' : 'Jasny motyw';
  localStorage.setItem('acc_theme', t);
}
let theme = localStorage.getItem('acc_theme') || 'dark';
applyTheme(theme);
themeToggle.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark'));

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
        copyBtn.textContent = 'Skopiowano';
        setTimeout(() => copyBtn.textContent = 'Kopiuj', 1400);
      });

      const cleanBtn = document.createElement('button');
      cleanBtn.className = 'code-btn';
      cleanBtn.textContent = 'Bez komentarzy';
      cleanBtn.addEventListener('click', () => {
        const cleaned = code.split('\n').filter(l => !l.trim().startsWith('#') && !l.trim().startsWith('//')).join('\n');
        navigator.clipboard.writeText(cleaned);
        cleanBtn.textContent = 'Skopiowano';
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
  avatar.textContent = role === 'bot' ? 'K' : 'U';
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
    del.textContent = 'x';
    del.title = 'Usun czat';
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

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const msg = input.value.trim();
  if (!msg) return;

  addRow(msg, 'user');
  input.value = '';
  send.disabled = true;

  const { bubble } = addRow('', 'bot');
  bubble.classList.add('typing');
  bubble.textContent = 'Mysle...';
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
    bubble.textContent = 'Blad: ' + err.message;
  } finally {
    send.disabled = false;
    input.focus();
  }
});

if (user) showApp();
</script>
</body>
</html>"""

LANGS = {
    "pl": "Odpowiadaj po polsku.",
    "en": "Reply in English.",
    "de": "Antworte auf Deutsch.",
    "es": "Responde en espanol.",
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
            return JSONResponse({"error": "Napisz cos"}, status_code=400)

        if not os.getenv("GROQ_API_KEY"):
            return JSONResponse({"error": "Brak GROQ_API_KEY"}, status_code=500)

        lang_instruction = LANGS.get(lang_code, LANGS["pl"])

        ctx_parts = []
        if project.get("lang"): ctx_parts.append(f"Jezyk/wersja: {project['lang']}")
        if project.get("stack"): ctx_parts.append(f"Stack: {project['stack']}")
        if project.get("rules"): ctx_parts.append(f"Konwencje: {project['rules']}")
        ctx_text = "\n".join(ctx_parts)

        if mode == "mentor":
            mode_instruction = (
                "Tryb MENTOR: najpierw krotko wyjasnij DLACZEGO tak, wskaz 1-2 ryzykowne miejsca, "
                "dopiero potem podaj minimalny kod. Badz zwiezly."
            )
        else:
            mode_instruction = (
                "Tryb KOD: dawaj konkretny, gotowy kod. Krotko wyjasnij co robi. "
                "Jesli nie jestes pewien, napisz to wprost."
            )

        system = (
            f"Jestes asystentem programisty. {lang_instruction} {mode_instruction} "
            f"Kod formatuj w blokach ```."
        )
        if ctx_text:
            system += f"\n\nKontekst projektu uzytkownika:\n{ctx_text}"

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
                yield f"\n[Blad: {e}]"

        return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
