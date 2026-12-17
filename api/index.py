import os
import json
from groq import Groq
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI()

MODEL = "llama-3.3-70b-versatile"

HTML = r"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Code Assistant</title>
<style>
:root{--bg:#212121;--sidebar:#171717;--panel:#2f2f2f;--text:#ececec;--muted:#9b9b9b;--accent:#10a37f;--border:#383838;--code-bg:#0d0d0d;--warn:#f59e0b;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);height:100vh;display:flex;overflow:hidden}
.sidebar{width:270px;background:var(--sidebar);display:flex;flex-direction:column;padding:12px;border-right:1px solid var(--border);gap:8px}
.sidebar h1{font-size:.95rem;font-weight:600;padding:6px 8px}
.new-chat{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px;border-radius:8px;cursor:pointer;text-align:left;font-size:.9rem}
.new-chat:hover{background:#2a2a2a}
.label{font-size:.75rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-top:8px;padding-left:4px}
.mode-group{display:flex;gap:4px}
.mode-btn{flex:1;background:transparent;border:1px solid var(--border);color:var(--muted);padding:8px;border-radius:8px;cursor:pointer;font-size:.82rem}
.mode-btn.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.ctx-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px;border-radius:8px;cursor:pointer;font-size:.88rem;text-align:left}
.ctx-btn:hover{background:#2a2a2a}
.lang-select{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px;border-radius:8px;font-size:.85rem;cursor:pointer;margin-top:auto}
.history-item{padding:8px 10px;border-radius:6px;font-size:.83rem;color:var(--muted);cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.history-item:hover{background:#2a2a2a;color:var(--text)}
.main{flex:1;display:flex;flex-direction:column;max-width:920px;margin:0 auto;width:100%}
#chat{flex:1;overflow-y:auto;padding:24px 16px;display:flex;flex-direction:column;gap:20px}
.msg-row{display:flex;gap:14px;align-items:flex-start}
.msg-row.user{justify-content:flex-end}
.avatar{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1rem;flex-shrink:0}
.avatar.bot{background:var(--accent);color:#fff}
.avatar.user{background:#5e5e5e;color:#fff}
.bubble{max-width:78%;padding:10px 14px;border-radius:14px;line-height:1.6;font-size:.95rem;white-space:pre-wrap;word-wrap:break-word}
.msg-row.user .bubble{background:var(--panel);border-bottom-right-radius:4px}
.msg-row.bot .bubble{background:transparent;padding-left:0}
.bubble code{background:var(--code-bg);padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;font-size:.88rem}
.code-block{position:relative;background:var(--code-bg);border:1px solid var(--border);border-radius:10px;margin:10px 0;overflow:hidden}
.code-block pre{padding:12px 14px;overflow-x:auto;font-family:ui-monospace,monospace;font-size:.85rem;line-height:1.5;color:#e5e5e5}
.code-actions{position:absolute;top:6px;right:6px;display:flex;gap:4px}
.code-btn{background:#2a2a2a;border:1px solid var(--border);color:var(--muted);padding:4px 8px;font-size:.72rem;border-radius:6px;cursor:pointer}
.code-btn:hover{color:var(--text)}
.typing{color:var(--muted);font-style:italic}
.alert{background:rgba(245,158,11,.12);border:1px solid rgba(245,158,11,.4);color:#fbbf24;padding:10px 12px;border-radius:8px;font-size:.85rem;margin-top:8px}
.confidence-badge{display:inline-block;font-size:.75rem;padding:3px 8px;border-radius:999px;margin-bottom:6px}
.conf-high{background:rgba(16,163,127,.2);color:#34d399;border:1px solid rgba(16,163,127,.4)}
.conf-medium{background:rgba(245,158,11,.2);color:#fbbf24;border:1px solid rgba(245,158,11,.4)}
.conf-low{background:rgba(239,68,68,.2);color:#f87171;border:1px solid rgba(239,68,68,.4)}
.input-wrap{padding:12px 16px 20px}
.form{background:var(--panel);border:1px solid var(--border);border-radius:16px;display:flex;align-items:center;padding:8px 8px 8px 16px;gap:8px}
.form input{flex:1;background:transparent;border:none;color:var(--text);font-size:.95rem;outline:none;padding:6px 0}
.send-btn{background:var(--accent);border:none;color:#fff;width:34px;height:34px;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:1rem}
.send-btn:disabled{opacity:.4;cursor:not-allowed}
.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:50}
.modal-backdrop.open{display:flex}
.modal{background:var(--sidebar);border:1px solid var(--border);border-radius:14px;padding:20px;width:min(520px,92vw);max-height:85vh;overflow-y:auto}
.modal h2{font-size:1rem;margin-bottom:14px}
.modal label{display:block;font-size:.8rem;color:var(--muted);margin:10px 0 4px}
.modal input,.modal textarea,.modal select{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:8px 10px;border-radius:8px;font-size:.88rem;font-family:inherit;outline:none}
.modal textarea{min-height:90px;resize:vertical}
.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:16px}
.btn-secondary{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 14px;border-radius:8px;cursor:pointer}
.btn-primary{background:var(--accent);border:none;color:#fff;padding:8px 14px;border-radius:8px;cursor:pointer;font-weight:600}
@media (max-width:760px){.sidebar{display:none}.bubble{max-width:90%}}
</style>
</head>
<body>
<aside class="sidebar">
  <h1>🤖 AI Code Assistant</h1>
  <button class="new-chat" id="clear" type="button">＋ Nowy czat</button>

  <div class="label">Tryb</div>
  <div class="mode-group">
    <button class="mode-btn active" id="mode-code" type="button">Kod</button>
    <button class="mode-btn" id="mode-mentor" type="button">Mentor</button>
  </div>

  <div class="label">Kontekst projektu</div>
  <button class="ctx-btn" id="open-context" type="button">⚙️ Mój projekt</button>

  <div class="label">Historia</div>
  <div id="history-list" style="overflow-y:auto;max-height:220px"></div>

  <select class="lang-select" id="lang">
    <option value="pl">Polski</option>
    <option value="en">English</option>
    <option value="de">Deutsch</option>
    <option value="es">Español</option>
  </select>
</aside>

<main class="main">
  <div id="chat"></div>
  <div class="input-wrap">
    <form class="form" id="form">
      <input id="input" placeholder="Napisz wiadomość..." autocomplete="off">
      <button class="send-btn" id="send" type="submit">➤</button>
    </form>
  </div>
</main>

<div class="modal-backdrop" id="ctx-modal">
  <div class="modal">
    <h2>Kontekst projektu</h2>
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
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');
const send = document.getElementById('send');
const lang = document.getElementById('lang');
const clearBtn = document.getElementById('clear');
const modeCode = document.getElementById('mode-code');
const modeMentor = document.getElementById('mode-mentor');
const openCtx = document.getElementById('open-context');
const ctxModal = document.getElementById('ctx-modal');
const ctxLang = document.getElementById('ctx-lang');
const ctxStack = document.getElementById('ctx-stack');
const ctxRules = document.getElementById('ctx-rules');
const ctxSave = document.getElementById('ctx-save');
const ctxCancel = document.getElementById('ctx-cancel');
const historyList = document.getElementById('history-list');

let history = [];
let mode = localStorage.getItem('acc_mode') || 'code';
let projectCtx = JSON.parse(localStorage.getItem('acc_ctx') || '{"lang":"","stack":"","rules":""}');
let sessions = JSON.parse(localStorage.getItem('acc_sessions') || '[]');

function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

function setMode(m){
  mode = m;
  localStorage.setItem('acc_mode', m);
  modeCode.classList.toggle('active', m === 'code');
  modeMentor.classList.toggle('active', m === 'mentor');
}

modeCode.addEventListener('click', () => setMode('code'));
modeMentor.addEventListener('click', () => setMode('mentor'));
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
  avatar.textContent = role === 'bot' ? '🤖' : '👤';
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
  sessions.slice().reverse().forEach((s, idx) => {
    const div = document.createElement('div');
    div.className = 'history-item';
    div.textContent = s.title || 'Rozmowa';
    div.addEventListener('click', () => {
      history = s.messages || [];
      chat.innerHTML = '';
      history.forEach(m => addRow(m.text, m.role === 'user' ? 'user' : 'bot'));
    });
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
            f"Kod formatuj w blokach ```. "
            f"Zawsze na początku odpowiedzi dodaj linię: [PEWNOŚĆ: wysoka/średnia/niska] "
            f"i jeśli są ryzykowne miejsca, dodaj linię: [RYZYKO: krótki opis]."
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
