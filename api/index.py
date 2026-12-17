import os
import base64
from groq import Groq
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI()

MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

HTML = r"""<!DOCTYPE html>
<html lang="pl" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Kodra</title>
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
.auth-btn{display:flex;align-items:center;justify-content:center;width:100%;padding:11px;border-radius:9px;border:1px solid var(--border);background:transparent;color:var(--text);font-size:.88rem;font-weight:500;cursor:pointer;margin-bottom:10px;transition:background .15s,border-color .15s}
.auth-btn:hover{background:var(--panel);border-color:var(--accent-soft)}
.divider{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:.72rem;margin:16px 0}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--border)}
.email-input{width:100%;padding:11px 12px;border-radius:9px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:.88rem;margin-bottom:10px;outline:none}
.email-input:focus{border-color:var(--accent-soft)}
.login-note{font-size:.7rem;color:var(--muted);margin-top:16px;line-height:1.45}

.sidebar{width:260px;background:var(--sidebar);display:flex;flex-direction:column;padding:14px 12px;border-right:1px solid var(--border);gap:10px}
.brand h1{font-size:1.15rem;font-weight:700;letter-spacing:-.02em}
.brand span{font-size:.66rem;color:var(--muted);letter-spacing:.03em;text-transform:uppercase}
.new-chat{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;text-align:left;font-size:.86rem;font-weight:500}
.new-chat:hover{background:var(--panel);border-color:var(--accent-soft)}
.label{font-size:.68rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-top:8px;padding-left:4px}
.ctx-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 12px;border-radius:9px;cursor:pointer;font-size:.84rem;text-align:left}
.ctx-btn:hover{background:var(--panel)}
.history-wrap{overflow-y:auto;max-height:170px;display:flex;flex-direction:column;gap:2px}
.history-item{display:flex;align-items:center;justify-content:space-between;padding:7px 9px;border-radius:6px;font-size:.8rem;color:var(--muted);cursor:pointer;gap:6px}
.history-item:hover{background:var(--panel);color:var(--text)}
.history-title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.history-del{background:transparent;border:none;color:var(--muted);cursor:pointer;font-size:.8rem;padding:2px 5px;border-radius:4px}
.history-del:hover{color:#ef4444}
.side-footer{margin-top:auto;display:flex;flex-direction:column;gap:8px}
.user-chip{display:flex;align-items:center;padding:8px 10px;border-radius:9px;background:var(--panel);font-size:.78rem;color:var(--text)}
.theme-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:9px;cursor:pointer;font-size:.8rem}
.theme-btn:hover{background:var(--panel)}

.main{flex:1;display:flex;flex-direction:column;max-width:860px;margin:0 auto;width:100%}
#chat{flex:1;overflow-y:auto;padding:28px 18px;display:flex;flex-direction:column;gap:18px}
.msg-row{display:flex}
.msg-row.user{justify-content:flex-end}
.bubble{max-width:80%;padding:10px 14px;border-radius:12px;line-height:1.62;font-size:.93rem;white-space:pre-wrap;word-wrap:break-word}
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
.form input[type=text]{flex:1;min-width:150px;background:transparent;border:none;color:var(--text);font-size:.92rem;outline:none;padding:6px 0}
.attach-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:6px 10px;border-radius:9px;cursor:pointer;font-size:.78rem}
.attach-btn:hover{background:var(--sidebar)}
.send-btn{background:var(--accent);border:none;color:#fff;padding:0 16px;height:34px;border-radius:9px;cursor:pointer;font-size:.82rem;font-weight:600}
.send-btn:disabled{opacity:.4;cursor:not-allowed}
.preview-row{display:flex;gap:8px;flex-wrap:wrap;padding:0 18px 8px}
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
.settings-row button:hover{border-color:var(--accent-soft)}
.verify-code{font-family:ui-monospace,monospace;font-size:1.4rem;letter-spacing:.3em;text-align:center;padding:14px;background:var(--code-bg);border:1px dashed var(--accent-soft);border-radius:10px;margin:12px 0;color:var(--accent-soft)}
@media (max-width:760px){.sidebar{display:none}.bubble{max-width:90%}}
</style>
</head>
<body>

<div class="login-screen" id="login-screen">
  <div class="login-card">
    <h2>Kodra</h2>
    <p class="tagline" data-i18n="tagline">Asystent programisty, ktory mowi prawde o tym, czego nie wie.</p>
    <button class="auth-btn" id="auth-google" data-i18n="login_google">Kontynuuj z Google</button>
    <button class="auth-btn" id="auth-github" data-i18n="login_github">Kontynuuj z GitHub</button>
    <div class="divider" data-i18n="login_or_email">lub e-mailem</div>
    <input class="email-input" id="auth-email" placeholder="twoj@email.com" type="email">
    <button class="auth-btn" id="auth-email-btn" data-i18n="login_email_btn">Wejdz z e-mailem</button>
    <p class="login-note" data-i18n="login_note">Demo logowanie — dane zapisuja sie tylko lokalnie w przegladarce.</p>
  </div>
</div>

<aside class="sidebar hidden" id="sidebar">
  <div class="brand">
    <h1>Kodra</h1>
    <span data-i18n="brand_sub">asystent programisty</span>
  </div>
  <button class="new-chat" id="clear" type="button" data-i18n="new_chat">Nowy czat</button>
  <div class="label" data-i18n="history">Historia</div>
  <div class="history-wrap" id="history-list"></div>
  <div class="label" data-i18n="project_context">Kontekst projektu</div>
  <button class="ctx-btn" id="open-context" type="button" data-i18n="my_project">Moj projekt</button>
  <div class="side-footer">
    <div class="user-chip"><span id="user-name">Gosc</span></div>
    <button class="theme-btn" id="open-settings" type="button" data-i18n="settings">Ustawienia</button>
    <button class="theme-btn" id="logout" type="button" data-i18n="logout">Wyloguj</button>
  </div>
</aside>

<main class="main hidden" id="main">
  <div id="chat"></div>
  <div class="preview-row" id="preview-row"></div>
  <div class="input-wrap">
    <form class="form" id="form">
      <input id="input" type="text" placeholder="Napisz wiadomosc..." data-i18n-ph="input_placeholder" autocomplete="off">
      <button class="attach-btn" id="attach-btn" type="button" data-i18n="attach">Zdjecie</button>
      <input id="file-input" type="file" accept="image/*" style="display:none">
      <button class="send-btn" id="send" type="submit" data-i18n="send">Wyslij</button>
    </form>
  </div>
</main>

<div class="modal-backdrop" id="ctx-modal">
  <div class="modal">
    <h2 data-i18n="ctx_title">Kontekst projektu</h2>
    <p class="hint" data-i18n="ctx_hint">Podaj informacje o swoim projekcie — AI bedzie je znac przy kazdej odpowiedzi.</p>
    <label data-i18n="ctx_lang_label">Jezyk / wersja</label>
    <input id="ctx-lang" placeholder="np. Python 3.12, FastAPI">
    <label data-i18n="ctx_stack_label">Frameworki / biblioteki</label>
    <input id="ctx-stack" placeholder="np. React, Tailwind, PostgreSQL">
    <label data-i18n="ctx_rules_label">Konwencje / preferencje</label>
    <textarea id="ctx-rules" placeholder="np. uzywam type hints, PEP8"></textarea>
    <div class="modal-actions">
      <button class="btn-secondary" id="ctx-cancel" type="button" data-i18n="cancel">Anuluj</button>
      <button class="btn-primary" id="ctx-save" type="button" data-i18n="save">Zapisz</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="settings-modal">
  <div class="modal">
    <h2 data-i18n="settings_title">Ustawienia</h2>
    <div class="settings-row">
      <div>
        <div data-i18n="set_email">E-mail</div>
        <div style="font-size:.72rem;color:var(--muted)" id="set-email-val">—</div>
      </div>
      <button id="btn-change-email" type="button" data-i18n="change">Zmien</button>
    </div>
    <div class="settings-row">
      <div>
        <div data-i18n="set_password">Haslo</div>
        <div style="font-size:.72rem;color:var(--muted)">********</div>
      </div>
      <button id="btn-change-pass" type="button" data-i18n="change">Zmien</button>
    </div>
    <div class="settings-row">
      <div>
        <div data-i18n="set_verify">Weryfikacja e-mail</div>
        <div style="font-size:.72rem;color:var(--muted)" id="set-verify-val">—</div>
      </div>
      <button id="btn-verify" type="button" data-i18n="verify">Weryfikuj</button>
    </div>
    <div class="settings-row">
      <div data-i18n="set_lang">Jezyk interfejsu</div>
      <select id="lang-select" style="width:auto">
        <option value="pl">Polski</option>
        <option value="en">English</option>
        <option value="de">Deutsch</option>
        <option value="es">Espanol</option>
      </select>
    </div>
    <div class="settings-row">
      <div data-i18n="set_theme">Motyw</div>
      <select id="theme-select" style="width:auto">
        <option value="dark" data-i18n="theme_dark">Ciemny</option>
        <option value="light" data-i18n="theme_light">Jasny</option>
      </select>
    </div>
    <div class="modal-actions">
      <button class="btn-primary" id="settings-close" type="button" data-i18n="close">Zamknij</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="verify-modal">
  <div class="modal">
    <h2 data-i18n="verify_title">Weryfikacja e-mail</h2>
    <p class="hint" data-i18n="verify_hint">To demo — ponizej widoczny jest kod, ktory normalnie przyszedlby na Twoj e-mail.</p>
    <div class="verify-code" id="verify-code">000000</div>
    <input id="verify-input" placeholder="Wpisz kod" maxlength="6">
    <div class="modal-actions">
      <button class="btn-secondary" id="verify-cancel" type="button" data-i18n="cancel">Anuluj</button>
      <button class="btn-primary" id="verify-confirm" type="button" data-i18n="confirm">Potwierdz</button>
    </div>
  </div>
</div>

<script>
const I18N = {
  pl: {
    tagline: "Asystent programisty, ktory mowi prawde o tym, czego nie wie.",
    login_google: "Kontynuuj z Google",
    login_github: "Kontynuuj z GitHub",
    login_or_email: "lub e-mailem",
    login_email_btn: "Wejdz z e-mailem",
    login_note: "Demo logowanie — dane zapisuja sie tylko lokalnie w przegladarce.",
    brand_sub: "asystent programisty",
    new_chat: "Nowy czat",
    history: "Historia",
    project_context: "Kontekst projektu",
    my_project: "Moj projekt",
    settings: "Ustawienia",
    logout: "Wyloguj",
    input_placeholder: "Napisz wiadomosc...",
    send: "Wyslij",
    attach: "Zdjecie",
    ctx_title: "Kontekst projektu",
    ctx_hint: "Podaj informacje o swoim projekcie — AI bedzie je znac przy kazdej odpowiedzi.",
    ctx_lang_label: "Jezyk / wersja",
    ctx_stack_label: "Frameworki / biblioteki",
    ctx_rules_label: "Konwencje / preferencje",
    cancel: "Anuluj",
    save: "Zapisz",
    settings_title: "Ustawienia",
    set_email: "E-mail",
    set_password: "Haslo",
    set_verify: "Weryfikacja e-mail",
    set_lang: "Jezyk interfejsu",
    set_theme: "Motyw",
    theme_dark: "Ciemny",
    theme_light: "Jasny",
    close: "Zamknij",
    change: "Zmien",
    verify: "Weryfikuj",
    verify_title: "Weryfikacja e-mail",
    verify_hint: "To demo — ponizej widoczny jest kod, ktory normalnie przyszedlby na Twoj e-mail.",
    confirm: "Potwierdz"
  },
  en: {
    tagline: "A coding assistant that tells the truth about what it doesn't know.",
    login_google: "Continue with Google",
    login_github: "Continue with GitHub",
    login_or_email: "or with e-mail",
    login_email_btn: "Sign in with e-mail",
    login_note: "Demo login — data is stored locally in your browser only.",
    brand_sub: "coding assistant",
    new_chat: "New chat",
    history: "History",
    project_context: "Project context",
    my_project: "My project",
    settings: "Settings",
    logout: "Log out",
    input_placeholder: "Type a message...",
    send: "Send",
    attach: "Photo",
    ctx_title: "Project context",
    ctx_hint: "Tell the AI about your project — it will use it in every answer.",
    ctx_lang_label: "Language / version",
    ctx_stack_label: "Frameworks / libraries",
    ctx_rules_label: "Conventions / preferences",
    cancel: "Cancel",
    save: "Save",
    settings_title: "Settings",
    set_email: "E-mail",
    set_password: "Password",
    set_verify: "E-mail verification",
    set_lang: "Interface language",
    set_theme: "Theme",
    theme_dark: "Dark",
    theme_light: "Light",
    close: "Close",
    change: "Change",
    verify: "Verify",
    verify_title: "E-mail verification",
    verify_hint: "This is a demo — the code below would normally arrive in your inbox.",
    confirm: "Confirm"
  },
  de: {
    tagline: "Ein Coding-Assistent, der die Wahrheit sagt, wenn er etwas nicht weiss.",
    login_google: "Mit Google fortfahren",
    login_github: "Mit GitHub fortfahren",
    login_or_email: "oder per E-Mail",
    login_email_btn: "Mit E-Mail anmelden",
    login_note: "Demo-Login — Daten werden nur lokal im Browser gespeichert.",
    brand_sub: "coding-assistent",
    new_chat: "Neuer Chat",
    history: "Verlauf",
    project_context: "Projektkontext",
    my_project: "Mein Projekt",
    settings: "Einstellungen",
    logout: "Abmelden",
    input_placeholder: "Nachricht schreiben...",
    send: "Senden",
    attach: "Foto",
    ctx_title: "Projektkontext",
    ctx_hint: "Erzaehle der KI von deinem Projekt — sie nutzt es in jeder Antwort.",
    ctx_lang_label: "Sprache / Version",
    ctx_stack_label: "Frameworks / Bibliotheken",
    ctx_rules_label: "Konventionen / Praeferenzen",
    cancel: "Abbrechen",
    save: "Speichern",
    settings_title: "Einstellungen",
    set_email: "E-Mail",
    set_password: "Passwort",
    set_verify: "E-Mail-Verifizierung",
    set_lang: "Oberflaechensprache",
    set_theme: "Theme",
    theme_dark: "Dunkel",
    theme_light: "Hell",
    close: "Schliessen",
    change: "Aendern",
    verify: "Verifizieren",
    verify_title: "E-Mail-Verifizierung",
    verify_hint: "Demo — der Code unten wuerde normalerweise in deinem Postfach landen.",
    confirm: "Bestaetigen"
  },
  es: {
    tagline: "Un asistente de programacion que dice la verdad sobre lo que no sabe.",
    login_google: "Continuar con Google",
    login_github: "Continuar con GitHub",
    login_or_email: "o con correo",
    login_email_btn: "Entrar con correo",
    login_note: "Login demo — los datos se guardan solo en tu navegador.",
    brand_sub: "asistente de codigo",
    new_chat: "Nuevo chat",
    history: "Historial",
    project_context: "Contexto del proyecto",
    my_project: "Mi proyecto",
    settings: "Ajustes",
    logout: "Cerrar sesion",
    input_placeholder: "Escribe un mensaje...",
    send: "Enviar",
    attach: "Foto",
    ctx_title: "Contexto del proyecto",
    ctx_hint: "Cuentale a la IA sobre tu proyecto — lo usara en cada respuesta.",
    ctx_lang_label: "Lenguaje / version",
    ctx_stack_label: "Frameworks / librerias",
    ctx_rules_label: "Convenciones / preferencias",
    cancel: "Cancelar",
    save: "Guardar",
    settings_title: "Ajustes",
    set_email: "Correo",
    set_password: "Contrasena",
    set_verify: "Verificacion de correo",
    set_lang: "Idioma de la interfaz",
    set_theme: "Tema",
    theme_dark: "Oscuro",
    theme_light: "Claro",
    close: "Cerrar",
    change: "Cambiar",
    verify: "Verificar",
    verify_title: "Verificacion de correo",
    verify_hint: "Demo — el codigo de abajo llegaria a tu bandeja de entrada.",
    confirm: "Confirmar"
  }
};

const loginScreen = document.getElementById('login-screen');
const sidebar = document.getElementById('sidebar');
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
const langSelect = document.getElementById('lang-select');
const themeSelect = document.getElementById('theme-select');
const setEmailVal = document.getElementById('set-email-val');
const setVerifyVal = document.getElementById('set-verify-val');
const btnChangeEmail = document.getElementById('btn-change-email');
const btnChangePass = document.getElementById('btn-change-pass');
const btnVerify = document.getElementById('btn-verify');
const verifyModal = document.getElementById('verify-modal');
const verifyCodeEl = document.getElementById('verify-code');
const verifyInput = document.getElementById('verify-input');
const verifyCancel = document.getElementById('verify-cancel');
const verifyConfirm = document.getElementById('verify-confirm');
const attachBtn = document.getElementById('attach-btn');
const fileInput = document.getElementById('file-input');
const previewRow = document.getElementById('preview-row');

let user = JSON.parse(localStorage.getItem('acc_user') || 'null');
let history = [];
let projectCtx = JSON.parse(localStorage.getItem('acc_ctx') || '{"lang":"","stack":"","rules":""}');
let sessions = JSON.parse(localStorage.getItem('acc_sessions') || '[]');
let uiLang = localStorage.getItem('acc_lang') || 'pl';
let theme = localStorage.getItem('acc_theme') || 'dark';
let attachments = [];

function applyTheme(t){
  theme = t;
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('acc_theme', t);
  themeSelect.value = t;
}
function applyLang(l){
  uiLang = l;
  localStorage.setItem('acc_lang', l);
  document.documentElement.lang = l;
  const dict = I18N[l] || I18N.pl;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) el.textContent = dict[key];
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const key = el.getAttribute('data-i18n-ph');
    if (dict[key]) el.setAttribute('placeholder', dict[key]);
  });
  langSelect.value = l;
}
applyTheme(theme);
applyLang(uiLang);
langSelect.addEventListener('change', (e) => applyLang(e.target.value));
themeSelect.addEventListener('change', (e) => applyTheme(e.target.value));

function loginAs(name, provider){
  user = { name, provider, email: provider === 'email' ? (name.includes('@') ? name : name + '@example.com') : (name.replace(/\s+/g,'').toLowerCase() + '@example.com'), verified: false, password: '********' };
  localStorage.setItem('acc_user', JSON.stringify(user));
  showApp();
}
document.getElementById('auth-google').addEventListener('click', () => loginAs('Google User', 'google'));
document.getElementById('auth-github').addEventListener('click', () => loginAs('GitHub User', 'github'));
document.getElementById('auth-email-btn').addEventListener('click', () => {
  const val = document.getElementById('auth-email').value.trim();
  if (!val) return;
  loginAs(val, 'email');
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
  userName.textContent = user.name;
  setEmailVal.textContent = user.email || '—';
  setVerifyVal.textContent = user.verified ? 'Verified' : 'Not verified';
}

openSettings.addEventListener('click', () => {
  if (user) {
    setEmailVal.textContent = user.email || '—';
    setVerifyVal.textContent = user.verified ? 'Verified' : 'Not verified';
  }
  settingsModal.classList.add('open');
});
settingsClose.addEventListener('click', () => settingsModal.classList.remove('open'));

btnChangeEmail.addEventListener('click', () => {
  const neu = prompt('New e-mail:', user?.email || '');
  if (neu && neu.includes('@')) {
    user.email = neu;
    user.verified = false;
    localStorage.setItem('acc_user', JSON.stringify(user));
    setEmailVal.textContent = neu;
    setVerifyVal.textContent = 'Not verified';
  }
});
btnChangePass.addEventListener('click', () => {
  const neu = prompt('New password (min 6 chars):');
  if (neu && neu.length >= 6) {
    user.password = '********';
    localStorage.setItem('acc_user', JSON.stringify(user));
    alert('Password changed (demo)');
  }
});
btnVerify.addEventListener('click', () => {
  if (!user?.email) return;
  const code = String(Math.floor(100000 + Math.random() * 900000));
  verifyCodeEl.textContent = code;
  verifyInput.value = '';
  verifyModal.classList.add('open');
  verifyConfirm.onclick = () => {
    if (verifyInput.value.trim() === code) {
      user.verified = true;
      localStorage.setItem('acc_user', JSON.stringify(user));
      setVerifyVal.textContent = 'Verified';
      verifyModal.classList.remove('open');
    } else {
      alert('Wrong code');
    }
  };
});
verifyCancel.addEventListener('click', () => verifyModal.classList.remove('open'));

function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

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

// ZALACZNIKI
attachBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', () => {
  const file = fileInput.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const dataUrl = reader.result;
    attachments.push({ dataUrl, mime: file.type });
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
    del.addEventListener('click', () => {
      attachments.splice(idx, 1);
      renderPreview();
    });
    div.appendChild(img);
    div.appendChild(del);
    previewRow.appendChild(div);
  });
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
      copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(code);
        copyBtn.textContent = 'Copied';
        setTimeout(() => copyBtn.textContent = 'Copy', 1400);
      });
      const cleanBtn = document.createElement('button');
      cleanBtn.className = 'code-btn';
      cleanBtn.textContent = 'No comments';
      cleanBtn.addEventListener('click', () => {
        const cleaned = code.split('\n').filter(l => !l.trim().startsWith('#') && !l.trim().startsWith('//')).join('\n');
        navigator.clipboard.writeText(cleaned);
        cleanBtn.textContent = 'Copied';
        setTimeout(() => cleanBtn.textContent = 'No comments', 1400);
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
      chat.innerHTML = '';
      history.forEach(m => addRow(m.text, m.role === 'user' ? 'user' : 'bot', m.images));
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

function saveSession(){
  if (!history.length) return;
  const title = (history[0]?.text || 'Chat').slice(0, 40);
  sessions.push({ title, messages: history.slice(-8), ts: Date.now() });
  if (sessions.length > 15) sessions = sessions.slice(-15);
  localStorage.setItem('acc_sessions', JSON.stringify(sessions));
  renderHistory();
}

clearBtn.addEventListener('click', () => {
  saveSession();
  history = [];
  attachments = [];
  renderPreview();
  chat.innerHTML = '';
  input.focus();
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
        lang: uiLang,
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
        project = data.get("project") or {}
        images = data.get("images") or []

        if not user_msg and not images:
            return JSONResponse({"error": "Napisz cos lub dodaj zdjecie"}, status_code=400)
        if not os.getenv("GROQ_API_KEY"):
            return JSONResponse({"error": "Brak GROQ_API_KEY"}, status_code=500)

        lang_instruction = LANGS.get(lang_code, LANGS["pl"])

        ctx_parts = []
        if project.get("lang"): ctx_parts.append(f"Jezyk/wersja: {project['lang']}")
        if project.get("stack"): ctx_parts.append(f"Stack: {project['stack']}")
        if project.get("rules"): ctx_parts.append(f"Konwencje: {project['rules']}")
        ctx_text = "\n".join(ctx_parts)

        system = (
            f"Jestes asystentem programisty. {lang_instruction} "
            f"Dawaj konkretny kod, krotko wyjasnij co robi, uczciwie mow o niepewnosci. "
            f"Kod formatuj w blokach ```."
        )
        if ctx_text:
            system += f"\n\nKontekst projektu:\n{ctx_text}"

        messages = [{"role": "system", "content": system}]
        for item in history[-6:]:
            role = "user" if item.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": item.get("text", "")})

        if images:
            content = []
            if user_msg:
                content.append({"type": "text", "text": user_msg})
            for img in images:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": img.get("data")}
                })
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
