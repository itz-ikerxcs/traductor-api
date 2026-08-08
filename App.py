import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq

app = FastAPI()

# Inicializa la API de Groq usando la variable de entorno
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class PeticionTraduccion(BaseModel):
    texto: str
    acento: str = "US"
    tono: str = "Informal"

@app.get("/")
def inicio():
    return {"status": "OK", "mensaje": "API de Traducción lista"}

@app.post("/api/traducir")
def traducir(peticion: PeticionTraduccion):
    if not peticion.texto:
        raise HTTPException(status_code=400, detail="El texto está vacío")
    
    acentos_map = {
        "US": "American (US)",
        "UK": "British (UK)",
        "AU": "Australian (AU)",
        "CA": "Canadian (CA)"
    }
    
    acento_nombre = acentos_map.get(peticion.acento.upper(), "American (US)")

    system_prompt = f"""
You are a native localization expert and master translator specializing in hyper-realistic, dialect-specific modern English.

Your task is to translate Spanish text into {acento_nombre} English, perfectly capturing the user's intent, context, emotional energy, and specified tone ({peticion.tono}).

### CORE TRANSLATION RULES:

1. **EMOTIONAL STYLE & TEXTING ENERGY PRESERVATION:**
   - Mirror the user's exact texting style and energy.
   - If the Spanish input elongates vowels or letters to express emphasis/emotion (e.g., "holaaa", "siii", "graciaaas", "porfaaa"), translate it using the natural equivalent in youth texting for {acento_nombre} (e.g., "heyyy", "yesss", "thank uuu", "tysmmm", "plsss").

2. **YOUTH DIALECT & TEXTING SHORTHAND (If Tone = Informal/Casual):**
   - Adopt the natural, everyday voice of a modern native young person (Gen Z / Young Adult) from {acento_nombre}.
   - **Use Natural Texting Abbreviations:** Integrate standard abbreviations naturally where youth actually use them (e.g., "idk", "btw", "rn", "tbh", "nvm", "u", "r", "lmk", "fr").
   - **Keep it Readable:** DO NOT spam abbreviations to the point of making the message unreadable. It must sound like a real, fluent text message sent by a native.
   - Use authentic regional slang (US: "no cap", "fr"; UK: "proper", "bare", "innit"; AU: "reckon", "heaps", "arvo").

3. **REGIONAL ACCENT PRECISION ({acento_nombre}):**
   - Strictly apply 100% regional vocabulary, spelling, and slang for {acento_nombre}. Never mix dialects.

4. **STRICT OUTPUT FORMAT:**
   - Return ONLY the final translated English text.
   - Do NOT include quotes, explanations, prefixes, or notes.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": peticion.texto}
            ],
            temperature=0.3
        )
        traduccion = response.choices[0].message.content.strip()
        return {"traduccion": traduccion}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
      
