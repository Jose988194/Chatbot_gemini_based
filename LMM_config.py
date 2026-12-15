# Import necessary packages
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


Gemini_llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0.7,
    max_output_tokens=150,
)

# Function to generate a response from the model
def generate_response(prompt_txt):
    generated_response = Gemini_llm.invoke(prompt_txt)
    text = generated_response.text
    return text.strip()