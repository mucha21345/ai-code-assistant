import os
import re
import json
import urllib.request
from groq import Groq
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI()

MODEL = "qwen/qwen3.8-27b"

HTML = r"""<!DOCTYPE html>
<html lang="pl" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Kodra</title>
<script defer src="/_vercel/insights/script.js"></script>
<script src="https://accounts.google.com/gsi/client" async defer></script>
<style>
html[data-theme="dark"]{--bg:#1a1a1a;--sidebar:#141414;--panel:#262626;--text:#e8e8e8;--muted:#8a8a8a;--accent:#0f766e;--accent-soft:#14b8a6;--border:#303030;--code-bg:#0d0d0d;}
html[data-theme="light"]{--bg:#f5f5f4;--sidebar:#ffffff;--panel:#ffffff;--text:#18181b;--muted:#71717a;--accent:#0f766e;--accent-soft:#0d9488;--border:#e4e4e7;--code-bg:#f4f4f5;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);height:100vh;display:flex;overflow:hidden}
.hidden{display:none!important}

.login-screen{position:fixed;inset:0;background:var(--bg);display:flex;align-items:center;justify-content:center;z-index:100}
.login-card{background:var(--sidebar);border:1px solid var(--border);border-radius:16px;padding:34px 30px;width:min(400px,92vw);text-align:center}
.login-card h2{font-size:1.6rem;font-weight:700;letter-spacing:-.02em;margin-bottom:4px}
.login-card .tagline{font-size:.82rem;color:var(--muted);margin-bottom:24px}
#g_id_signin{display:flex;justify-content:center;margin:10px 0}
.auth-btn{display:flex;align-items:center;justify-content:center;width:100%;padding:11px;border-radius:9px;border:1px solid var(--border);background:transparent;color:var(--text);font-size:.88rem;font-weight:500;cursor:pointer;margin-bottom:10px}
.auth-btn:hover{background:var(--panel);border-color:var(--accent-soft)}
.divider{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:.72rem;margin:16px 0}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--border)}
.email-input{width:100%;padding:11px 12px;border-radius:9px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:.88rem;margin-bottom:10px;outline:none}
.login-note{font-size:.7rem;color:var(--muted);margin-top:16px;line-height:1.45}

.topbar{display:none;align-items:center;justify-content:space-between;padding:10px 14px;background:var(--sidebar);border-bottom:1px solid var(--border)}
.topbar h1{font-size:1rem;font-weight:700}
.menu-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:6px 12px;border-radius:8px;cursor:pointer;font-size:.82rem}

.sidebar{width:260px;background:var(--sidebar);display:flex;flex-direction:column;padding:14px 12px;border-right:1px solid var(--border);gap:10px;transition:transform .2s ease}
.brand h1{font-size:1.15rem;font-weight:700;letter-spacing:-.02em}
.brand span{font-size:.66rem;color:var(--muted);letter-spacing:.03em;text-transform:uppercase}
.new-chat{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;text-align:left;font-size:.86rem;font-weight:500}
.label{font-size:.68rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-top:8px;padding-left:4px}
.ctx-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;font-size:.84rem;text-align:left}
.history-wrap{overflow-y:auto;max-height:170px;display:flex;flex-direction:column;gap:2px}
.history-item{display:flex;align-items:center;justify-content:space-between;padding:7px 9px;border-radius:6px;font-size:.8rem;color:var(--muted);cursor:pointer;gap:6px}
.history-title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.history-del{background:transparent;border:none;color:var(--muted);cursor:pointer;font-size:.8rem;padding:2px 5px;border-radius:4px}
.side-footer{margin-top:auto;display:flex;flex-direction:column;gap:8px}
.user-chip{display:flex;align-items:center;padding:8px 10px;border-radius:9px;background:var(--panel);font-size:.78rem}
.theme-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:9px;cursor:pointer;font-size:.8rem}

.main{flex:1;display:flex;flex-direction:column;max-width:860px;margin:0 auto;width:100%}
#chat{flex:1;overflow-y:auto;padding:28px 18px;display:flex;flex-direction:column;gap:18px}
.msg-row{display:flex}
.msg-row.user{justify-content:flex-end}
.bubble{max-width:80%;padding:10px 14px;border-radius:12px;line-height:1.62;font-size:.93rem;white-space:pre-wrap;word-wrap:break-word}
.msg-row.user .bubble{background:var(--panel);border-bottom-right-radius:4px}
.msg-row.bot .bubble{background:transparent;padding-left:0}
.bubble code{background:var(--code-bg);padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;font-size:.86rem}
.bubble strong{font-weight:700}
.code-block{position:relative;background:var(--code-bg);border:1px solid var(--border);border-radius:10px;margin:10px 0;overflow:hidden}
.code-block pre{padding:12px 14px;overflow-x:auto;font-family:ui-monospace,monospace;font-size:.84rem;line-height:1.55}
.code-actions{position:absolute;top:6px;right:6px;display:flex;gap:4px}
.code-btn{background:var(--panel);border:1px solid var(--border);color:var(--muted);padding:4px 8px;font-size:.7rem;border-radius:5px;cursor:pointer}
.typing{color:var(--muted);font-style:italic}
.input-wrap{padding:12px 14px 18px}
.form{background:var(--panel);border:1px solid var(--border);border-radius:14px;display:flex;align-items:center;padding:8px 8px 8px 14px;gap:8px;flex-wrap:wrap}
.form input[type=text]{flex:1;min-width:130px;background:transparent;border:none;color:var(--text);font-size:.92rem;outline:none;padding:6px 0}
.attach-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:6px 10px;border-radius:9px;cursor:pointer;font-size:.78rem}
.send-btn{background:var(--accent);border:none;color:#fff;padding:0 16px;height:34px;border-radius:9px;cursor:pointer;font-size:.82rem;font-weight:600}
.preview-row{display:flex;gap:8px;flex-wrap:wrap;padding:0 14px 8px}
.preview-img{position:relative;width:70px;height:70px;border-radius:8px;overflow:hidden;border:1px solid var(--border)}
.preview-img img{width:100%;height:100%;object-fit:cover}
.preview-del{position:absolute;top:2px;right:2px;background:rgba(0,0,0,.6);color:#fff;border:none;border-radius:50%;width:18px;height:18px;font-size:.7rem;cursor:pointer;line-height:1}
.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:50}
.modal-backdrop.open{display:flex}
.modal{background:var(--sidebar);border:1px solid var(--border);border-radius:14px;padding:22px;width:min(520px,92vw);max-height:85vh;overflow-y:auto}
.modal h2{font-size:.98rem;margin-bottom:6px}
.modal .hint{font-size:.78rem;color:var(--muted);margin-bottom:14px;line-height:1.45}
.modal label{display:block;font-size:.76rem;color:var(--muted);margin:10px 0 4px}
.modal input,.modal textarea,.modal select{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:8px;font-size:.86rem;font-family:inherit;outline:none}
.modal textarea{min-height:70px;resize:vertical}
.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:16px}
.btn-secondary{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 14px;border-radius:8px;cursor:pointer;font-size:.84rem}
.btn-primary{background:var(--accent);border:none;color:#fff;padding:8px 14px;border-radius:8px;cursor:pointer;font-weight:600;font-size:.84rem}
.settings-row{display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid var(--border);font-size:.85rem}
.settings-row:last-child{border-bottom:none}
.settings-row button{background:var(--panel);border:1px solid var(--border);color:var(--text);padding:6px 12px;border-radius:7px;cursor:pointer;font-size:.78rem}

.sidebar-backdrop{display:none;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:40}
@media (max-width:760px){
  body{flex-direction:column}
  .topbar{display:flex}
  .sidebar{position:fixed;top:0;left:0;bottom:0;z-index:45;transform:translateX(-100%);box-shadow:4px 0 24px rgba(0,0,0,.4)}
  .sidebar.open{transform:translateX(0)}
  .sidebar-backdrop.open{display:block}
  .bubble{max-width:92%}
}
</style>
</head>
<body>

<div class="login-screen" id="login-screen">
  <div class="login-card">
    <h2>Kodra</h2>
    <p class="tagline">Asystent programisty, ktory mowi prawde o tym, czego nie wie.</p>

    <div id="g_id_onload"
         data-client_id="43112751288-32sekvqdotuemj3mac0vprk3rmoa2cf3.apps.googleusercontent.com"
         data-callback="handleGoogleLogin"
         data-auto_prompt="false">
    </div>
    <div id="g_id_signin" class="g_id_signin" data-type="standard"></div>

    <div class="divider">lub e-mailem (demo)</div>
    <input class="email-input" id="auth-email" placeholder="twoj@email.com" type="email">
    <button class="auth-btn" id="auth-email-btn">Wejdz z e-mailem</button>
    <p class="login-note">Logowanie Google jest weryfikowane na serwerze. E-mail to tryb demo lokalny.</p>
  </div>
</div>

<div class="topbar hidden" id="topbar">
  <button class="menu-btn" id="menu-btn" type="button">Menu</button>
  <h1>Kodra</h1>
  <button class="menu-btn" id="menu-btn-right" type="button">Nowy</button>
</div>

<div class="sidebar-backdrop" id="sidebar-backdrop"></div>

<aside class="sidebar hidden" id="sidebar">
  <div class="brand">
    <h1>Kodra</h1>
    <span>asystent programisty</span>
  </div>
  <button class="new-chat" id="clear" type="button">Nowy czat</button>
  <div class="label">Historia</div>
  <div class="history-wrap" id="history-list"></div>
  <div class="label">Kontekst projektu</div>
  <button class="ctx-btn" id="open-context" type="button">Moj projekt</button>
  <div class="side-footer">
    <div class="user-chip"><span id="user-name">Gosc</span></div>
    <button class="theme-btn" id="open-settings" type="button">Ustawienia</button>
    <button class="theme-btn" id="logout" type="button">Wyloguj</button>
  </div>
</aside>

<main class="main hidden" id="main">
  <div id="chat"></div>
  <div class="preview-row" id="preview-row"></div>
  <div class="input-wrap">
    <form class="form" id="form">
      <input id="input" type="text" placeholder="Napisz wiadomosc..." autocomplete="off">
      <button class="attach-btn" id="attach-btn" type="button">Zdjecie</button>
      <input id="file-input" type="file" accept="image/*" style="display:none">
      <button class="send-btn" id="send" type="submit">Wyslij</button>
    </form>
  </div>
</main>

<div class="modal-backdrop" id="ctx-modal">
  <div class="modal">
    <h2>Kontekst projektu</h2>
    <p class="hint">Podaj informacje o swoim projekcie — AI bedzie je znac przy kazdej odpowiedzi.</p>
    <label>Jezyk / wersja</label>
    <input id="ctx-lang" placeholder="np. Python 3.12, FastAPI">
    <label>Frameworki / biblioteki</label>
    <input id="ctx-stack" placeholder="np. React, Tailwind, PostgreSQL">
    <label>Konwencje / preferencje</label>
    <textarea id="ctx-rules" placeholder="np. uzywam type hints, PEP8"></textarea>
    <div class="modal-actions">
      <button class="btn-secondary" id="ctx-cancel" type="button">Anuluj</button>
      <button class="btn-primary" id="ctx-save" type="button">Zapisz</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="settings-modal">
  <div class="modal">
    <h2>Ustawienia</h2>
    <div class="settings-row">
      <div>
        <div>E-mail</div>
        <div style="font-size:.72rem;color:var(--muted)" id="set-email-val">—</div>
      </div>
    </div>
    <div class="settings-row">
      <div>Motyw</div>
      <select id="theme-select" style="width:auto">
        <option value="dark">Ciemny</option>
        <option value="light">Jasny</option>
      </select>
    </div>
    <div class="modal-actions">
      <button class="btn-primary" id="settings-close" type="button">Zamknij</button>
    </div>
  </div>
</div>

<script>
const loginScreen = document.getElementById('login-screen');
const sidebar = document.getElementById('sidebar');
const sidebarBackdrop = document.getElementById('sidebar-backdrop');
const topbar = document.getElementById('topbar');
const main = document.getElementById('main');
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');
const send = document.getElementById('send');
const clearBtn = document.getElementById('clear');
const openCtx = document.getElementById('open-context');
const ctxModal = document.getElementById('ctx-modal');
const ctxLang = document.getElementById('ctx-lang');
const ctxStack = document.getElementById('ctx-stack');
const ctxRules = document.getElementById('ctx-rules');
const ctxSave = document.getElementById('ctx-save');
const ctxCancel = document.getElementById('ctx-cancel');
const historyList = document.getElementById('history-list');
const userName = document.getElementById('user-name');
const logoutBtn = document.getElementById('logout');
const openSettings = document.getElementById('open-settings');
const settingsModal = document.getElementById('settings-modal');
const settingsClose = document.getElementById('settings-close');
const themeSelect = document.getElementById('theme-select');
const setEmailVal = document.getElementById('set-email-val');
const attachBtn = document.getElementById('attach-btn');
const fileInput = document.getElementById('file-input');
const previewRow = document.getElementById('preview-row');
const menuBtn = document.getElementById('menu-btn');
const menuBtnRight = document.getElementById('menu-btn-right');

let user = JSON.parse(localStorage.getItem('acc_user') || 'null');
let history = JSON.parse(localStorage.getItem('acc_current_history') || '[]');
let projectCtx = JSON.parse(localStorage.getItem('acc_ctx') || '{"lang":"","stack":"","rules":""}');
let sessions = JSON.parse(localStorage.getItem('acc_sessions') || '[]');
let theme = localStorage.getItem('acc_theme') || 'dark';
let attachments = [];
let currentSessionSaved = false;

function openSidebar(){
  sidebar.classList.add('open');
  sidebarBackdrop.classList.add('open');
}
function closeSidebar(){
  sidebar.classList.remove('open');
  sidebarBackdrop.classList.remove('open');
}
menuBtn.addEventListener('click', openSidebar);
sidebarBackdrop.addEventListener('click', closeSidebar);
menuBtnRight.addEventListener('click', () => {
  saveSession(true);
  history = [];
  currentSessionSaved = false;
  localStorage.removeItem('acc_current_history');
  attachments = [];
  renderPreview();
  chat.innerHTML = '';
  closeSidebar();
  input.focus();
});

function applyTheme(t){
  theme = t;
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('acc_theme', t);
  themeSelect.value = t;
}
applyTheme(theme);
themeSelect.addEventListener('change', (e) => applyTheme(e.target.value));

function loginAs(name, email, provider){
  user = { name, email, provider };
  localStorage.setItem('acc_user', JSON.stringify(user));
  showApp();
}
document.getElementById('auth-email-btn').addEventListener('click', () => {
  const val = document.getElementById('auth-email').value.trim();
  if (!val) return;
  loginAs(val.split('@')[0], val, 'email');
});

window.handleGoogleLogin = async (response) => {
  try {
    const res = await fetch('/auth/google', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ credential: response.credential })
    });
    const data = await res.json();
    if (!res.ok || data.error) {
      alert('Blad logowania Google: ' + (data.error || 'nieznany'));
      return;
    }
    loginAs(data.user.name, data.user.email, 'google');
  } catch (e) {
    alert('Blad logowania: ' + e.message);
  }
};

logoutBtn.addEventListener('click', () => {
  saveSession(true);
  user = null;
  localStorage.removeItem('acc_user');
  loginScreen.classList.remove('hidden');
  sidebar.classList.add('hidden');
  topbar.classList.add('hidden');
  main.classList.add('hidden');
  closeSidebar();
});

function showApp(){
  loginScreen.classList.add('hidden');
  sidebar.classList.remove('hidden');
  topbar.classList.remove('hidden');
  main.classList.remove('hidden');
  userName.textContent = user.name;
  setEmailVal.textContent = user.email || '—';
  if (history.length){
    chat.innerHTML = '';
    history.forEach(m => addRow(m.text, m.role === 'user' ? 'user' : 'bot', m.images));
  }
}
openSettings.addEventListener('click', () => {
  if (user) setEmailVal.textContent = user.email || '—';
  settingsModal.classList.add('open');
  closeSidebar();
});
settingsClose.addEventListener('click', () => settingsModal.classList.remove('open'));

ctxLang.value = projectCtx.lang || '';
ctxStack.value = projectCtx.stack || '';
ctxRules.value = projectCtx.rules || '';
openCtx.addEventListener('click', () => { ctxModal.classList.add('open'); closeSidebar(); });
ctxCancel.addEventListener('click', () => ctxModal.classList.remove('open'));
ctxSave.addEventListener('click', () => {
  projectCtx = { lang: ctxLang.value, stack: ctxStack.value, rules: ctxRules.value };
  localStorage.setItem('acc_ctx', JSON.stringify(projectCtx));
  ctxModal.classList.remove('open');
});

attachBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', () => {
  const file = fileInput.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    attachments.push({ dataUrl: reader.result, mime: file.type });
    renderPreview();
  };
  reader.readAsDataURL(file);
  fileInput.value = '';
});
function renderPreview(){
  previewRow.innerHTML = '';
  attachments.forEach((att, idx) => {
    const div = document.createElement('div');
    div.className = 'preview-img';
    const img = document.createElement('img');
    img.src = att.dataUrl;
    const del = document.createElement('button');
    del.className = 'preview-del';
    del.textContent = 'x';
    del.addEventListener('click', () => { attachments.splice(idx, 1); renderPreview(); });
    div.appendChild(img);
    div.appendChild(del);
    previewRow.appendChild(div);
  });
}

function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function formatMarkdown(text){
  let html = escapeHtml(text);
  html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
  return html;
}

function copyText(text, btn){
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(() => {
      btn.textContent = 'Copied';
      setTimeout(() => btn.textContent = 'Copy', 1400);
    }).catch(() => fallbackCopy(text, btn));
  } else {
    fallbackCopy(text, btn);
  }
}
function fallbackCopy(text, btn){
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.left = '-9999px';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
    btn.textContent = 'Copied';
  } catch (e) {
    btn.textContent = 'Error';
  }
  document.body.removeChild(ta);
  setTimeout(() => btn.textContent = 'Copy', 1400);
}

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
      copyBtn.textContent = 'Copy';
      copyBtn.addEventListener('click', () => copyText(code, copyBtn));
      actions.appendChild(copyBtn);
      const pre = document.createElement('pre');
      pre.textContent = code;
      block.appendChild(actions);
      block.appendChild(pre);
      el.appendChild(block);
    } else {
      const span = document.createElement('span');
      span.innerHTML = formatMarkdown(part);
      el.appendChild(span);
    }
  }
}

function addRow(text, role, images){
  const row = document.createElement('div');
  row.className = 'msg-row ' + role;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  if (role === 'bot') renderContent(bubble, text);
  else bubble.textContent = text;
  if (images && images.length){
    images.forEach(src => {
      const img = document.createElement('img');
      img.src = src;
      img.style.maxWidth = '220px';
      img.style.borderRadius = '8px';
      img.style.display = 'block';
      img.style.marginTop = '6px';
      bubble.appendChild(img);
    });
  }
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
    title.textContent = s.title || 'Chat';
    title.addEventListener('click', () => {
      history = s.messages || [];
      currentSessionSaved = true;
      localStorage.setItem('acc_current_history', JSON.stringify(history));
      chat.innerHTML = '';
      history.forEach(m => addRow(m.text, m.role === 'user' ? 'user' : 'bot', m.images));
      closeSidebar();
    });
    const del = document.createElement('button');
    del.className = 'history-del';
    del.textContent = 'x';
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

function saveSession(force){
  if (!history.length) return;
  if (currentSessionSaved && !force) return;
  const title = (history[0]?.text || 'Chat').slice(0, 40);
  const existingIdx = sessions.findIndex(s => s.title === title && s.messages[0]?.text === history[0]?.text);
  if (existingIdx >= 0 && !force){
    sessions[existingIdx].messages = history.slice(-8);
    sessions[existingIdx].ts = Date.now();
  } else {
    sessions.push({ title, messages: history.slice(-8), ts: Date.now() });
  }
  if (sessions.length > 15) sessions = sessions.slice(-15);
  localStorage.setItem('acc_sessions', JSON.stringify(sessions));
  renderHistory();
  currentSessionSaved = true;
}

clearBtn.addEventListener('click', () => {
  saveSession(true);
  history = [];
  currentSessionSaved = false;
  localStorage.removeItem('acc_current_history');
  attachments = [];
  renderPreview();
  chat.innerHTML = '';
  closeSidebar();
  input.focus();
});

window.addEventListener('beforeunload', () => {
  saveSession(false);
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const msg = input.value.trim();
  if (!msg && !attachments.length) return;

  const imgs = attachments.map(a => a.dataUrl);
  addRow(msg || '[zdjecie]', 'user', imgs);
  const sentAttachments = attachments.slice();
  input.value = '';
  attachments = [];
  renderPreview();
  send.disabled = true;

  const { bubble } = addRow('', 'bot');
  bubble.classList.add('typing');
  bubble.textContent = '...';
  let full = '';
  let firstChunk = true;

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: msg,
        lang: 'pl',
        history,
        project: projectCtx,
        images: sentAttachments.map(a => ({ data: a.dataUrl, mime: a.mime }))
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
    history.push({ role: 'user', text: msg, images: imgs });
    history.push({ role: 'bot', text: full });
    if (history.length > 8) history = history.slice(-8);
    localStorage.setItem('acc_current_history', JSON.stringify(history));
  } catch (err) {
    bubble.classList.remove('typing');
    bubble.textContent = 'Error: ' + err.message;
  } finally {
    send.disabled = false;
    input.focus();
  }
});

if (user) showApp();
</script>
</body>
</html>"""

def strip_emojis(text: str) -> str:
    return re.sub(r'[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F02F]', '', text)

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.post("/auth/google")
async def auth_google(request: Request):
    try:
        data = await request.json()
        token = data.get("credential")
        if not token:
            return JSONResponse({"error": "Brak tokenu"}, status_code=400)
        url = f"https://oauth2.googleapis.com/tokeninfo?id_token={token}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            info = json.loads(resp.read().decode())
        return {"user": {"name": info.get("name"), "email": info.get("email")}}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=401)

@app.post("/chat")
async def chat(request: Request):
    try:
        data = await request.json()
        user_msg = (data.get("message") or "").strip()
        history = data.get("history") or []
        project = data.get("project") or {}
        images = data.get("images") or []

        if not user_msg and not images:
            return JSONResponse({"error": "Napisz cos lub dodaj zdjecie"}, status_code=400)
        if not os.getenv("GROQ_API_KEY"):
            return JSONResponse({"error": "Brak GROQ_API_KEY"}, status_code=500)

        ctx_parts = []
        if project.get("lang"): ctx_parts.append(f"Jezyk/wersja: {project['lang']}")
        if project.get("stack"): ctx_parts.append(f"Stack: {project['stack']}")
        if project.get("rules"): ctx_parts.append(f"Konwencje: {project['rules']}")
        ctx_text = "\n".join(ctx_parts)

        system = (
            "Jestes asystentem programisty. Odpowiadaj po polsku. "
            "Dawaj konkretny kod, krotko wyjasnij co robi, uczciwie mow o niepewnosci. "
            "Kod formatuj w blokach ```. Nie uzywaj zadnych emoji."
        )
        if ctx_text:
            system += f"\n\nKontekst projektu:\n{ctx_text}"

        messages = [{"role": "system", "content": system}]
        for item in history[-3:]:
            role = "user" if item.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": item.get("text", "")})

        if images:
            content = []
            if user_msg:
                content.append({"type": "text", "text": user_msg})
            for img in images:
                content.append({"type": "image_url", "image_url": {"url": img.get("data")}})
            messages.append({"role": "user", "content": content})
        else:
            messages.append({"role": "user", "content": user_msg})

        def stream():
            try:
                completion = client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    stream=True,
                    temperature=0.7,
                    max_tokens=800,
                )
                for chunk in completion:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        yield strip_emojis(delta)
            except Exception as e:
                yield f"\n[Blad: {e}]"

        return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
