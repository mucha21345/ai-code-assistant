import os
from pathlib import Path
from groq import Groq
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.templating import Jinja2Templates

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI()

MODEL = "llama-3.3-70b-versatile"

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
