from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from LMM_config import generate_response
import warnings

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


messages = [
    {
        "role": "system",
        "content": "You are a helpful assistant. Give short and concise answers in 2-3 lines"
    }
    ]


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request= request
    )

@app.post("/chatbot")
async def handle_prompt(request: Request):
    global messages

    data = await request.json()
    input_text = data["prompt"]

    messages.append({"role": "user", "content": input_text})
    messages[:] = [messages[0]] + messages[1:][-10:]

    # Generate a response using the LLM
    response = generate_response(messages)
    
    #Añadimos el prompt y la respuesta al historial
    messages.append({"role": "assistant", "content": response})

    return response