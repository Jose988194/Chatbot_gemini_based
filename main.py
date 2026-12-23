from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from LMM_config import generate_Gemini, Gemini_flash, Gemini_3_8
from local_LLM_config import generate_ollama
from memory import init_db, save_message, get_history
from rag import retrieve_context
from typing import Literal
from pydantic import BaseModel
import warnings
import uvicorn

templates = Jinja2Templates(directory="templates")
app = FastAPI(title="Chatbot")
init_db()
app.mount("/static", StaticFiles(directory="static"), name="static")
warnings.filterwarnings("ignore")
origins = [
    "http://127.0.0.1:8000"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_credentials = True,
    allow_methods =["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    prompt: str
    model: Literal["gemini_flash", "gemini_3_8", "qwen3:4b-instruct"] = "gemini_flash"
    session_id: str

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request= request
    )

@app.get("/history")
def history(session_id: str):
    return get_history(session_id, limit=50, include_system=False)

@app.post("/chatbot")
def handle_prompt(req: ChatRequest): 

    save_message(req.session_id, role="user", content=req.prompt)
    messages = get_history(req.session_id, limit=10, include_system=True)

    context = retrieve_context(req.prompt, k=4)

    if context:
        rag_instruction = (
            "\n\nUsa la siguiente información de los documentos oficiales de la empresa para responder. "
            "Si la respuesta está en el contexto, cita siempre la fuente y el número de página "
            "(por ejemplo: [Fuente: archivo.pdf, pág. 1]). "
            "Si la información NO aparece en el contexto proporcionado, indícalo claramente "
            "en lugar de inventar datos.\n\n"
            f"CONTEXTO DE DOCUMENTOS:\n{context}"
        )
        messages[0] = {
            "role": "system",
            "content": messages[0]["content"] + rag_instruction
        }

    if req.model == "gemini_flash":
        print("Generando respuesta con gemini flash")
        response = generate_Gemini(messages, Gemini_flash) 
    elif req.model == "gemini_3_8":
       print("Generando respuesta con gemini 3.8")
       response = generate_Gemini(messages, Gemini_3_8)
    else:
        print("Generando respuesta con el modelo Ollama...")
        response = generate_ollama(messages)
    
    save_message(req.session_id, role="assistant", content=response)
       
    return response

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)