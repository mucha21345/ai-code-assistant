import os
import google.generativeai as genai
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

app = FastAPI()
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

LANGS = {
    "pl": "Odpowiadaj po polsku.",
    "en": "Reply in English.",
    "de": "Antworte auf Deutsch.",
    "es": "Responde en español.",
}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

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
