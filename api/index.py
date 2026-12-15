import os
import google.generativeai as genai
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

app = FastAPI()

HTML = """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<title>AI Code Assistant</title>
<style>
body{font-family:system-ui;background:#0f172a;color:#e2e8f0;height:100vh;display:flex;flex-direction:column;margin:0}
header{padding:1rem;background:#1e293b;display:flex;justify-content:space-between;align-items:center}
#chat{flex:1;overflow-y:auto;padding:1rem;display:flex;flex-direction:column;gap:.75rem}
.msg{max-width:80%;padding:.75rem 1rem;border-radius:12px;white-space:pre-wrap}
.user{align-self:flex-end;background:#2563eb}
.bot{align-self:flex-start;background:#1e293b;border:1px solid #334155}
form{display:flex;gap:.5rem;padding:1rem;background:#1e293b}
input{flex:1;padding:.75rem;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#e2e8f0}
button{padding:.75rem 1.5rem;border-radius:8px;border:none;background:#2563eb;color:#fff;cursor:pointer}
select{background:#334155;color:#e2e8f0;border:none;padding:.5rem;border-radius:6px}
</style>
</head>
<body>
<header>
<h1>🤖 AI Code Assistant</h1>
<select id="lang">
<option value="pl">Polski</option>
<option value="en">English</option>
<option value="de">Deutsch</option>
<option value="es">Español</option>
</select>
</header>
<div id="chat"></div>
<form id="form">
<input id="input" placeholder="Zapytaj o kod..." autocomplete="off">
<button id="send" type="submit">Wyślij</button>
</form>
<script>
const chat=document.getElementById('chat'),form=document.getElementById('form'),input=document.getElementById('input'),send=document.getElementById('send'),lang=document.getElementById('lang');
function addMsg(t,c){const d=document.createElement('div');d.className='msg '+c;d.textContent=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;}
form.addEventListener('submit',async e=>{
e.preventDefault();const m=input.value.trim();if(!m)return;addMsg(m,'user');input.value='';send.disabled=true;
try{const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m,lang:lang.value})});const d=await r.json();addMsg(d.reply,'bot');}
catch(err){addMsg('Błąd: '+err.message,'bot');}
finally{send.disabled=false;input.focus();}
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
    data = await request.json()
    user_msg = data.get("message", "").strip()
    lang = data.get("lang", "pl")

    if not user_msg:
        return {"reply": "Napisz coś :)"}

    system = f"Jesteś asystentem programisty. {LANGS.get(lang, LANGS['pl'])}"
    response = model.generate_content(f"{system}\n\nUżytkownik: {user_msg}")
    return {"reply": response.text}
