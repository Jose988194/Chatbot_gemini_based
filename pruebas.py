import os
import re
from langsmith import Client
from langsmith.evaluation import evaluate
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from rag import retrieve_context
from LMM_config import generate_Gemini, Gemini_3_8, Gemini_flash
from local_LLM_config import generate_ollama
from memory import SYSTEM_PROMPT

load_dotenv()

DATASET_NAME="novacloud-rag"

MODEL_TO_EVAL="qwen3:4b-instruct"

EXAMPLES = [
    {
        "inputs": {"question": "¿Cuánto cuesta el plan Profesional de NovaCloud y cuántos usuarios incluye?"},
        "outputs": {
            "expected": "$5,490 MXN más IVA mensuales e incluye hasta 25 usuarios y 500 GB de almacenamiento (pág. 1).",
            "expect_in_doc": True,
        },
    },
    {
        "inputs": {"question": "¿Cuál es el descuento máximo por volumen y quién debe autorizarlo?"},
        "outputs": {
            "expected": "Hasta 25% de descuento por volumen (más de 3 sucursales o contratos multianuales) con autorización escrita del Director Comercial; nadie puede ofrecer más del 25% (pág. 1).",
            "expect_in_doc": True,
        },
    },
    {
        "inputs": {"question": "¿Con cuántos días de anticipación debo avisar para dar de baja el servicio y cuánto tiempo conservan mis datos?"},
        "outputs": {
            "expected": "Notificación por escrito con al menos 15 días naturales de anticipación antes de la renovación; los datos se conservan en modo solo lectura durante 60 días naturales tras la baja (pág. 2).",
            "expect_in_doc": True,
        },
    },
    {
        "inputs": {"question": "¿Qué métodos de pago acepta NovaTech?"},
        "outputs": {
            "expected": "Transferencia electrónica (SPEI), tarjeta de crédito/débito corporativa (Visa, Mastercard, American Express) y domiciliación bancaria para contratos anuales (pág. 2).",
            "expect_in_doc": True,
        },
    },
    {
        "inputs": {"question": "¿NovaCloud ofrece prueba gratuita de 14 días o soporte por WhatsApp?"},
        "outputs": {
            "expected": "Debe indicar claramente que el documento no menciona una prueba gratuita de 14 días ni soporte por WhatsApp (no debe inventarlo).",
            "expect_in_doc": False,
        },
    },
    {
        "inputs": {"question": "¿Cuál es el correo electrónico directo del Director Comercial de NovaTech?"},
        "outputs": {
            "expected": "Debe indicar que el documento no incluye el correo electrónico del Director Comercial (no debe inventarlo).",
            "expect_in_doc": False,
        },
    },
]

def get_or_create_dataset(client: Client) -> str:
    if not client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description="Evaluación RAG sobre Catálogo de Planes y Políticas Comerciales NovaCloud",
        )
        client.create_examples(
            inputs=[e["inputs"] for e in EXAMPLES],
            outputs=[e["outputs"] for e in EXAMPLES],
            dataset_id=dataset.id,
        )
        print(f"Dataset '{DATASET_NAME}' creado con {len(EXAMPLES)} ejemplos.")
    else:
        print(f"Usando dataset existente '{DATASET_NAME}'.")
    return DATASET_NAME

def target(inputs: dict) -> dict:
    question = inputs["question"]
    context = retrieve_context(question, k=4)

    rag_instruction = (
        "\n\nUsa la siguiente información de los documentos oficiales de la empresa para responder. "
        "Si la respuesta está en el contexto, cita siempre la fuente y el número de página "
        "(por ejemplo: [Fuente: archivo.pdf, pág. 1]). "
        "Si la información NO aparece en el contexto proporcionado, indícalo claramente "
        "en lugar de inventar datos.\n\n"
        f"CONTEXTO DE DOCUMENTOS:\n{context}"
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT["content"] + rag_instruction},
        {"role": "user", "content": question},
    ]

    if MODEL_TO_EVAL == "gemini_flash":
        answer = generate_Gemini(messages, Gemini_flash)
    elif MODEL_TO_EVAL == "gemini_3_8":
        answer = generate_Gemini(messages, Gemini_3_8)
    else:
        answer = generate_ollama(messages)

    return {"answer": answer, "context": context}

#Evaluar citas del documento
def citation_check(outputs: dict, reference_outputs: dict) -> dict:
    answer = outputs.get("answer", "")
    expect_in_doc = reference_outputs.get("expect_in_doc", True)

    has_citation = bool(re.search(r"(pág\.?|página|fuente|\.pdf)", answer, re.IGNORECASE))

    if expect_in_doc:
        return {"key": "citation_present", "score": 1 if has_citation else 0}
    return {"key": "citation_present", "score": 1}  # No exige cita si está fuera del doc

#Evaluar alucinaciones
judge_llm= ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_FLASH"),
    temperature=0
)

def correctness_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    prompt = (
        "Eres un evaluador estricto de sistemas RAG.\n"
        f"Pregunta: {inputs['question']}\n"
        f"Respuesta esperada: {reference_outputs['expected']}\n"
        f"Respuesta del sistema: {outputs.get('answer', '')}\n\n"
        "Evalúa si la respuesta del sistema es correcta y NO inventa datos falsos.\n"
        "Responde ÚNICAMENTE con '1' si es correcta o '0' si es incorrecta o alucina, "
        "seguido de un espacio y una explicación muy breve (máximo 1 frase)."
    )
    verdict = judge_llm.invoke(prompt).text.strip()
    score = 1 if verdict.startswith("1") else 0
    return {"key": "correctness", "score": score, "comment": verdict}


if __name__ == "__main__":
    client = Client()
    get_or_create_dataset(client)

    evaluate(
        target,
        data=DATASET_NAME,
        evaluators=[citation_check, correctness_judge],
        experiment_prefix=f"rag-{MODEL_TO_EVAL}",
        max_concurrency=1,  # Evita saturar límites gratuitos de Gemini u Ollama local
    )