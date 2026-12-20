# Import necessary packages
import os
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
    temperature=0.9,
    max_output_tokens=150,
)

# Function to generate a response from the model
def generate_Gemini_flash(prompt_txt):
    generated_response = Gemini_flash.invoke(prompt_txt)
    text = generated_response.text
    return text.strip()

def generate_Gemini_3_8(prompt_txt):
    generated_response = Gemini_3_8.invoke(prompt_txt)
    text = generated_response.text
    return text.strip()