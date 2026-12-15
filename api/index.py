import os
import json
from google import genai
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
app = FastAPI()

HTML = """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Code Assistant</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; height: 100vh; display: flex; flex-direction: column; }
header { padding: 1rem; background: #1e293b; display: flex; justify-content: space-between; align-items: center; gap: 1rem; }
header h1 { font-size: 1.1rem; }
.controls { display: flex; gap: .5rem; align-items: center; }
select, .clear-btn { background: #334155; color: #e2e8f0; border: none; padding: .5rem .75rem; border-radius: 6px; cursor: pointer; font-size: .9rem; }
#chat { flex: 1; overflow-y: auto; padding: 1rem; display: flex; flex-direction: column; gap: .75rem; }
.msg { max-width: 85%; padding: .75rem 1rem; border-radius: 12px; white-space: pre-wrap; line-height: 1.5; font-size: .95rem; }
.user { align-self: flex-end; background: #2563eb; }
.bot { align-self: flex-start; background: #1e293b; border: 1px solid #334155; }
form { display: flex; gap: .5rem; padding: 1rem; background: #1e293b; }
input { flex: 1; padding: .75rem; border-radius: 8px; border: 1px solid #334155; background: #0f172a; color: #e2e8f0; outline: none; }
button[type=submit] { padding: .75rem 1.5rem; border-radius: 8px; border: none; background: #2563eb; color: #fff; cursor: pointer; font-weight: 600; }
button[type=submit]:disabled { opacity: .5; cursor: not-allowed; }
.typing { color: #94a3b8; font-style: italic; }
</style>
</head>
<body>
<header>
  <h1>🤖 AI Code Assistant</h1>
  <div class="controls">
    <select id="lang">
      <option value="pl">Polski</option>
      <option value="en">English</option>
      <option value="de">Deutsch</option>
      <option value="es">Español</option>
    </select>
    <button class="clear-btn" id="clear" type="button">Nowy czat</button>
  </div>
</header>
<div id="chat"></div>
<form id="form">
  <input id="input" placeholder="Zapytaj o kod..." autocomplete="off">
  <button id="send" type="submit">Wyślij</button>
</form>
<script>
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');
const send = document.getElementById('send');
const lang = document.getElementById('lang');
const clearBtn = document.getElementById('clear');

let history = [];

function addMsg(text, cls) {
  const div = document.createElement('div');
  div.className = 'msg ' + cls;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

clearBtn.addEventListener('click', () => {
  history = [];
  chat.innerHTML = '';
  input.focus();
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const msg = input.value.trim();
  if (!msg) return;

  addMsg(msg, 'user');
  input.value = '';
  send.disabled = true;

  const botDiv = addMsg('', 'bot');
  botDiv.classList.add('typing');
  botDiv.textContent = 'Myślę...';

  let full = '';

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: msg, lang: lang.value, history })
    });

    if (!res.ok) {
      const raw = await res.text();
      throw new Error(raw || ('HTTP ' + res.status));
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let firstChunk = true;

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      if (firstChunk) { botDiv.classList.remove('typing'); botDiv.textContent = ''; firstChunk = false; }
      full += chunk;
      botDiv.textContent = full;
      chat.scrollTop = chat.scrollHeight;
    }

    if (firstChunk) { botDiv.classList.remove('typing'); botDiv.textContent = '(pusta odpowiedź)'; }

    history.push({ role: 'user', text: msg });
    history.push({ role: 'bot', text: full });
    if (history.length > 8) history = history.slice(-8);
  } catch (err) {
    botDiv.classList.remove('typing');
    botDiv.textContent = 'Błąd: ' + err.message;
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

        if not user_msg:
            return JSONResponse({"error": "Napisz coś :)"}, status_code=400)

        if not os.getenv("GEMINI_API_KEY"):
            return JSONResponse({"error": "Brak GEMINI_API_KEY"}, status_code=500)

        lang_instruction = LANGS.get(lang_code, LANGS["pl"])

        context = ""
        for item in history[-4:]:
            who = "Użytkownik" if item.get("role") == "user" else "Asystent"
            context += f"{who}: {item.get('text', '')}\n"

        prompt = (
            f"Jesteś asystentem programisty. {lang_instruction} "
            f"Odpowiadaj krótko i konkretnie.\n\n"
            f"{context}Użytkownik: {user_msg}"
        )

        def stream():
            try:
                for chunk in client.models.generate_content_stream(
                    model="gemini-3.8-flash",
                    contents=prompt,
                ):
                    if chunk.text:
                        yield chunk.text
            except Exception as e:
                yield f"\n[Błąd: {e}]"

        return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
