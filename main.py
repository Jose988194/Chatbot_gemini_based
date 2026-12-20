from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from LMM_config import generate_Gemini, Gemini_flash, Gemini_3_8
from local_LLM_config import generate_ollama
from memory import build_memory
import warnings
import uvicorn

templates = Jinja2Templates(directory="templates")
app = FastAPI(title="Chatbot")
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

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request= request
    )

@app.post("/chatbot")
async def handle_prompt(request: Request):

    data = await request.json()
    input_text = data["prompt"]
    selectedModel = data["model"]  # Default model if not provided

    messages = build_memory(input_text)

    if selectedModel == "gemini_flash":
        print("Generando respuesta con gemini flash")
        response = generate_Gemini(messages, Gemini_flash) 
    elif selectedModel == "gemini_3_8":
       print("Generando respuesta con gemini 3.8")
       response = generate_Gemini(messages, Gemini_3_8)
    else:
        print("Generando respuesta con el modelo Ollama...")
        response = generate_ollama(messages)
    
    messages.append({"role": "assistant", "content": response})
       
    return response

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)