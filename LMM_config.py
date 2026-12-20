# Import necessary packages
import os
import re
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


Gemini_3_8 = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_3_8"),
    temperature=0.7,
    max_output_tokens=170,
)

Gemini_flash = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_FLASH"),
    temperature=0.7,
    max_output_tokens=150,
)

# Function to generate a response from the model
def generate_Gemini(prompt_txt, model_name):
    generated_response = model_name.invoke(prompt_txt)
    text = generated_response.text
    clear_response = re.sub(r'[^a-zA/-ZáéíóúÁÉÍÓÚñÑ\s]', '', text)
    return clear_response.strip()