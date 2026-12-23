# Chatbot RAG Corporativo (FastAPI + Gemini + Ollama + ChromaDB)

Aplicación web de chatbot especializado con arquitectura **RAG (Retrieval-Augmented Generation)**, desarrollada con **FastAPI** en el backend y **HTML/CSS/JavaScript** en el frontend. Permite consultar documentación oficial en PDF con citas de fuente y página, alternar entre modelos en la nube (**Google Gemini**) y un modelo local (**Qwen3** con **Ollama**), conservar memoria persistente en **SQLite** y evaluar el rendimiento del RAG mediante experimentos automatizados en **LangSmith**.

---

## Características

- **Sistema RAG sobre PDFs (ChromaDB):**
  - **Ingesta administrativa offline (`docs/` + `ingest.py`):** La carga de documentos está separada de la interfaz pública para evitar que los usuarios finales contaminen la base de conocimiento.
  - **Chunking con solapamiento y citas:** Extrae texto página por página (`pypdf`), divide los documentos con `RecursiveCharacterTextSplitter` y exige citar archivo y número de página (indicando claramente cuando la información no está en los documentos).
  - **Embeddings híbridos (nube o local):** Soporta **Google Gemini Embeddings** (por defecto) o **Ollama local** (`qwen3-embedding:0.6b`), usando colecciones separadas en ChromaDB (`docs_gemini` / `docs_ollama`) para evitar conflictos de dimensiones.
- **Soporte multimodelo:** Cambia directamente desde la interfaz entre:
  - **Gemini Flash** (modelo por defecto, configurado mediante `GEMINI_FLASH` en `.env`).
  - **Gemini 3.8** (configurado mediante `GEMINI_3_8` en `.env`).
  - **Qwen3-4B** (`qwen3:4b-instruct`) ejecutado de forma local con **Ollama**.
- **Configuración separada (nube vs. local):** `LMM_config.py` (terceros) y `local_LLM_config.py` (local) están separados para poder omitir el modo local fácilmente.
- **Memoria persistente con SQLite:** Guarda y recupera el historial por sesión (`session_id`) en `chat_history.db`, conservando el contexto al recargar o reiniciar el servidor, con botón `+ Nuevo chat`.
- **Evaluación con LangSmith (`pruebas.py`):** Crea un dataset de evaluación (`novacloud-rag`) y corre experimentos automatizados con verificador de citas y juez LLM (*LLM-as-a-Judge*) para comparar modelos en precisión, alucinaciones y latencia.
- **Validación con Pydantic:** Las peticiones a `/chatbot` se validan automáticamente mediante esquemas Pydantic.

---

## Estructura del proyecto

```text
Proyecto/
├── main.py               # Servidor FastAPI, rutas, validación Pydantic e integración RAG
├── rag.py                # Embeddings (Gemini / Ollama) y recuperación semántica en ChromaDB
├── ingest.py             # Pipeline CLI offline para procesar e indexar PDFs de docs/
├── pruebas.py            # Dataset y evaluación automatizada del RAG con LangSmith
├── LMM_config.py         # Configuración de modelos de terceros (Google Gemini)
├── local_LLM_config.py   # Configuración del modelo local (Ollama - qwen3:4b-instruct)
├── memory.py             # Memoria persistente con SQLite (chat_history.db) y prompt de sistema
├── docs/                 # Carpeta de PDFs oficiales a indexar
├── templates/
│   └── index.html        # Interfaz principal del chatbot (Jinja2)
├── static/
│   ├── script.js         # Lógica del cliente, sesiones, historial y selector de modelo
│   ├── style.css         # Estilos de la interfaz
│   ├── agent.png         # Avatar del asistente
│   ├── user.png          # Avatar del usuario
│   └── error.png         # Icono de error
├── .env.example          # Plantilla de variables de entorno
├── requirements.in       # Dependencias directas del proyecto
├── requirements.txt      # Dependencias congeladas para instalación con pip
└── README.MD             # Documentación del proyecto
```

---

## Separación de modelos (Terceros vs. Local)

La configuración de los modelos se dividió intencionalmente en dos archivos:

- **`LMM_config.py`**: Contiene únicamente los modelos de terceros en la nube (**Google Gemini**).
- **`local_LLM_config.py`**: Contiene únicamente la integración con el modelo local mediante **Ollama**.

### ¿Qué hacer si NO quieres o NO puedes usar el modelo local?

Si prefieres trabajar únicamente con los modelos de Google Gemini y no deseas instalar Ollama ni descargar modelos locales:

1. Mantén `EMBEDDING_PROVIDER="gemini"` en tu `.env` (los embeddings locales solo se importan si eliges `"ollama"`).
2. No necesitas incluir ni usar el archivo `local_LLM_config.py`.
3. En `main.py`, elimina la importación `from local_LLM_config import generate_ollama` y la rama `else` que llama a `generate_ollama(messages)`.
4. *(Opcional)* En `templates/index.html`, elimina el botón de `Qwen3-4B` dentro del selector de modelos.

---

## Requisitos previos

- **Python 3.10 o superior** instalado.
- **Clave API de Google Gemini** (para los LLMs y embeddings de Gemini; Google ofrece un nivel gratuito).
- *(Opcional, solo para modo local)* **Ollama** instalado en tu equipo.
- *(Opcional, solo para evaluación)* Cuenta y API key de **LangSmith**.

### Requisitos mínimos para el modelo local (`qwen3:4b-instruct`)

Si decides ejecutar el modelo local con Ollama, ten en cuenta los siguientes requisitos aproximados (versión cuantizada estándar de 4 bits):

- **Memoria RAM:** 8 GB recomendados (mínimo ~4–6 GB libres).
- **Almacenamiento:** ~3 GB de espacio libre en disco para `qwen3:4b-instruct` (y ~600 MB adicionales si descargas `qwen3-embedding:0.6b`).
- **GPU (opcional):** No es obligatoria (puede correr en CPU), pero contar con una GPU con al menos **4 GB de VRAM** mejora notablemente la velocidad de respuesta.

---

## Guía paso a paso para ejecutar el proyecto

### 1. Abre una terminal en la carpeta del proyecto

```bash
cd "ruta/a/Proyecto"
```

### 2. Crea un entorno virtual

```bash
python -m venv venv
```

### 3. Activa el entorno virtual

- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Linux / macOS:**
  ```bash
  source venv/bin/activate
  ```

### 4. Instala las dependencias

```bash
pip install -r requirements.txt
```

### 5. Configura las variables de entorno

Copia el archivo `.env.example` y renómbralo a `.env`:

- **Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```
- **Linux / macOS:**
  ```bash
  cp .env.example .env
  ```

Abre `.env` y rellena tus claves y configuración:

```env
########  LLM  ##########
GEMINI_API_KEY=tu_clave_api_de_gemini
GEMINI_FLASH="gemini-3.1-flash-lite"
GEMINI_3_8="gemini-3.8-flash"

#######  Modelos de embedding  ########
EMBEDDING_PROVIDER="gemini"
GEMINI_EMBEDDING_MODEL="models/gemini-embedding-001"
OLLAMA_EMBEDDING_MODEL="qwen3-embedding:0.6b"

#######  LangSmith (opcional)  #######
LANGSMITH_TRACING="true"
LANGSMITH_API_KEY="tu_api_key_de_langsmith"
LANGSMITH_PROJECT="mi_proyecto"
```

### 6. Descarga los modelos locales en Ollama *(opcional)*

Si vas a utilizar modelos locales, abre **Ollama** (desde el Menú Inicio o ejecutando `ollama serve` en una terminal) y descarga el LLM y/o el modelo de embeddings:

```bash
ollama pull qwen3:4b-instruct
ollama pull qwen3-embedding:0.6b
```

Verifica que se descargaron correctamente con:

```bash
ollama list
```

### 7. Indexa tus documentos PDF (RAG)

Coloca los archivos `.pdf` que deseas consultar dentro de la carpeta `docs/` y ejecuta el pipeline de ingesta:

```bash
python ingest.py
```

Esto extraerá el texto página por página, lo dividirá en fragmentos y los almacenará en ChromaDB (puedes volver a ejecutarlo al agregar nuevos PDFs sin duplicar fragmentos).

> **Nota:** Si cambias `EMBEDDING_PROVIDER` entre `"gemini"` y `"ollama"`, vuelve a correr `python ingest.py` para indexar los PDFs en la colección correspondiente (`docs_gemini` o `docs_ollama`).

### 8. Ejecuta el servidor

```bash
python main.py
```

### 9. Abre la aplicación en tu navegador

Accede a:

```text
http://127.0.0.1:8000
```

Desde la interfaz podrás consultar tus documentos, alternar entre **Gemini Flash**, **Gemini 3.8** y **Qwen3-4B**, conservar el historial al recargar y usar `+ Nuevo chat` para iniciar una sesión nueva.

---

## Evaluación del RAG con LangSmith *(opcional)*

Para medir precisión, citas de página y control de alucinaciones sobre el dataset de prueba:

1. Configura `LANGSMITH_API_KEY` y `LANGSMITH_TRACING="true"` en `.env`.
2. Ajusta `MODEL_TO_EVAL` dentro de `pruebas.py` (`"gemini_flash"`, `"gemini_3_8"` o `"qwen3:4b-instruct"`).
3. Ejecuta:
   ```bash
   python pruebas.py
   ```
4. Revisa y compara los experimentos generados en **LangSmith → Datasets & Experiments**.

---

## Endpoints disponibles

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Renderiza la interfaz web del chatbot (`templates/index.html`). |
| `GET` | `/history` | Devuelve el historial guardado en SQLite para un `session_id` (`?session_id=...`). |
| `POST` | `/chatbot` | Recibe un JSON validado con Pydantic (`prompt`, `model` y `session_id`), recupera contexto relevante de ChromaDB, guarda el intercambio en SQLite y devuelve la respuesta generada. |

---

## Advertencias

- **Recursos del equipo (modelos locales):** No utilices los modelos locales si tu equipo no cumple los requisitos mínimos, ya que su ejecución podría ralentizar o congelar la computadora.
- **Costos y límites de API:** El consumo de tokens y los posibles costos asociados a tu API key aumentarán conforme crezca la cantidad de documentos indexados y el tamaño del contexto enviado en cada consulta. Tenlo en cuenta si utilizas el nivel gratuito o cuentas de pago.
- **Privacidad y credenciales:** Nunca subas tu archivo `.env`, la base de datos `chat_history.db` ni los índices vectoriales a repositorios públicos. Asimismo, evita indexar documentos confidenciales con proveedores en la nube si no cumplen con las políticas de privacidad de tu organización (en ese caso, utiliza el modo 100 % local con Ollama).
