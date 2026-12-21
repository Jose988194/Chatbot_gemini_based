# Chatbot IA (FastAPI + Gemini + Ollama)

Aplicación web de chatbot impulsada por inteligencia artificial, desarrollada con **FastAPI** en el backend y **HTML/CSS/JavaScript** en el frontend. Permite conversar con un asistente profesional y alternar directamente desde la interfaz entre modelos en la nube (**Google Gemini**) y un modelo local (**Qwen3** ejecutado con **Ollama**), manteniendo memoria de los últimos mensajes de la conversación.

---

## Características

- **Soporte multimodelo:** Cambia fácilmente desde la interfaz entre:
  - **Gemini Flash** (modelo por defecto, configurado mediante la variable `GEMINI_FLASH` en `.env`).
  - **Gemini 3.8** (configurado mediante la variable `GEMINI_3_8` en `.env`).
  - **Qwen3-4B** (`qwen3:4b-instruct`) ejecutado de forma local mediante **Ollama**.
- **Configuración separada (nube vs. local):** La configuración de modelos de terceros (`LMM_config.py`) y la del modelo local (`local_LLM_config.py`) están divididas en archivos independientes para facilitar su mantenimiento o desactivación.
- **Memoria persistente con SQLite:** Guarda y recupera el historial de conversaciones por sesión (`session_id`) en una base de datos local SQLite (`chat_history.db`), conservando el contexto al recargar la página o reiniciar el servidor, con opción de iniciar una nueva conversación (`+ Nuevo chat`).
- **Validación con Pydantic:** Las peticiones al endpoint `/chatbot` se validan automáticamente mediante esquemas Pydantic.
- **Interfaz web interactiva:** Chat en tiempo real con selector desplegable de modelos, indicador de carga y manejo visual de errores.
- **Backend ligero:** Servido con FastAPI y Uvicorn.

---

## Estructura del proyecto

```text
Proyecto/
├── main.py               # Servidor FastAPI, rutas principales y configuración de CORS
├── LMM_config.py         # Configuración de modelos de terceros (Google Gemini)
├── local_LLM_config.py   # Configuración del modelo local (Ollama - qwen3:4b-instruct)
├── memory.py             # Memoria persistente con SQLite (chat_history.db) y prompt de sistema
├── templates/
│   └── index.html        # Interfaz principal del chatbot (Jinja2)
├── static/
│   ├── script.js         # Lógica del cliente, envío de mensajes y selector de modelo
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

Si prefieres trabajar únicamente con los modelos de Google Gemini y no deseas instalar Ollama ni descargar el modelo local:

1. No necesitas incluir ni usar el archivo `local_LLM_config.py`.
2. En `main.py`, elimina la importación `from local_LLM_config import generate_ollama` y la rama `else` que llama a `generate_ollama(messages)`.
3. *(Opcional)* En `templates/index.html`, elimina el botón de `Qwen3-4B` dentro del selector de modelos para que no aparezca en la interfaz.

---

## Requisitos previos

- **Python 3.10 o superior** instalado.
- **Clave API de Google Gemini** (para usar `Gemini Flash` y `Gemini 3.8`; Google ofrece un nivel gratuito).
- *(Opcional, solo para modo local)* **Ollama** instalado en tu equipo.

### Requisitos mínimos para el modelo local (`qwen3:4b-instruct`)

Si decides ejecutar el modelo local con Ollama, ten en cuenta los siguientes requisitos aproximados (en su versión cuantizada estándar de 4 bits):

- **Memoria RAM:** 8 GB recomendados (mínimo ~4–6 GB libres).
- **Almacenamiento:** ~3 GB de espacio libre en disco para descargar los pesos del modelo.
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

Abre `.env` y coloca tu clave API de Gemini junto con los identificadores de los modelos que deseas utilizar:

```env
GEMINI_API_KEY=tu_clave_api_de_gemini
GEMINI_FLASH="gemini-3.1-flash-lite"
GEMINI_3_8="gemini-3.8-flash"
```

### 6. Descarga el modelo local en Ollama *(opcional)*

Si vas a utilizar **Qwen3-4B** de forma local:

1. Instala Ollama desde [ollama.com](https://ollama.com/) y asegúrate de que el servicio esté ejecutándose.
2. Descarga el modelo desde la terminal con:
   ```bash
   ollama pull qwen3:4b-instruct
   ```
3. *(Opcional)* Verifica que el modelo se descargó correctamente listando tus modelos locales:
   ```bash
   ollama list
   ```

### 7. Ejecuta el servidor

Inicia la aplicación ejecutando `main.py`:

```bash
python main.py
```

### 8. Abre la aplicación en tu navegador

Accede a:

```text
http://127.0.0.1:8000
```

Desde la interfaz podrás escribir tus mensajes y alternar entre **Gemini Flash**, **Gemini 3.8** y **Qwen3-4B** con el menú desplegable junto al botón de envío.

---

## Endpoints disponibles

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Renderiza la interfaz web del chatbot (`templates/index.html`). |
| `GET` | `/history` | Devuelve el historial guardado en SQLite para un `session_id` (`?session_id=...`). |
| `POST` | `/chatbot` | Recibe un JSON validado con Pydantic (`prompt`, `model` y `session_id`), guarda el intercambio en SQLite y devuelve la respuesta generada. |

---

## Implementaciones futuras / En progreso

- **Sistema RAG sobre PDFs técnicos:** Indexación de documentos en base vectorial para responder preguntas especializadas con citas de documento y número de página.
- **Manejo estructurado de errores:** Respuestas controladas ante fallos de red, cuotas de API o desconexión de Ollama.
