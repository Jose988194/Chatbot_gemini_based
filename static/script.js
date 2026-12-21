// Bring the containers to this script
const messageContainer = document.getElementById("messages-container");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const dropdownButton = document.getElementById("dropdown-button");
const dropdownOptions = document.getElementById("dropdown-options");
const newChatButton = document.getElementById("new-chat-button");

const SESSION_STORAGE_KEY = "chat_session_id";
let selectedModel = "gemini_flash"; // Default model

function generateSessionId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
        return window.crypto.randomUUID();
    }
    return `session-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

function getOrCreateSessionId() {
    let id = localStorage.getItem(SESSION_STORAGE_KEY);
    if (!id) {
        id = generateSessionId();
        localStorage.setItem(SESSION_STORAGE_KEY, id);
    }
    return id;
}

let sessionId = getOrCreateSessionId();

// Abrir y cerrar el menú
dropdownButton.addEventListener("click", () => {
    dropdownOptions.classList.toggle("active");
});

// Seleccionar modelo
dropdownOptions.addEventListener("click", (event) => {
    const option = event.target.closest("button");

    if (!option) return;

    selectedModel = option.dataset.value;

    dropdownButton.innerHTML = `${option.textContent.trim()} <span>▲</span>`;

    dropdownOptions.classList.remove("active");
    console.log("Modelo seleccionado:", selectedModel);
});

// Add new message function
const addMessage = (message, role, imgSrc) => {
    const newMessage = document.createElement('div');
    const textElement = document.createElement('p');
    newMessage.className = `message ${role}`;
    const imgElement = document.createElement('img');
    imgElement.src = `${imgSrc}`;

    newMessage.appendChild(imgElement);
    textElement.innerText = message;
    newMessage.appendChild(textElement);
    messageContainer.append(newMessage);

    var clearDiv = document.createElement('div');
    clearDiv.style.clear = "both";
    messageContainer.appendChild(clearDiv);
    messageContainer.scrollTop = messageContainer.scrollHeight;
};

// Cargar historial de la sesión actual desde el backend
async function loadHistory() {
    try {
        const response = await fetch(`/history?session_id=${encodeURIComponent(sessionId)}`);
        if (!response.ok) return;

        const data = await response.json();
        const history = Array.isArray(data) ? data : (data.messages || []);

        messageContainer.innerHTML = "";
        history.forEach((item) => {
            if (item.role === "user") {
                addMessage(item.content, "user", "../static/user.png");
            } else if (item.role === "assistant") {
                addMessage(item.content, "aibot", "../static/agent.png");
            }
        });
    } catch (error) {
        console.warn("No se pudo cargar el historial:", error);
    }
}

// Iniciar una nueva conversación
function startNewChat() {
    sessionId = generateSessionId();
    localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
    messageContainer.innerHTML = "";
    messageInput.focus();
    console.log("Nueva sesión iniciada:", sessionId);
}

if (newChatButton) {
    newChatButton.addEventListener("click", startNewChat);
}

// Create POST function
async function makePostRequest(msg, selectedModel) {
    const url = '/chatbot';
    const requestBody = {
        prompt: msg,
        model: selectedModel,
        session_id: sessionId
    };

    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });

        if (!response.ok) {
            throw new Error(`Error HTTP: ${response.status}`);
        }

        const rawText = await response.text();
        try {
            const parsed = JSON.parse(rawText);
            if (typeof parsed === "string") return parsed;
            if (parsed && typeof parsed.response === "string") return parsed.response;
            return rawText;
        } catch {
            return rawText;
        }
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

// Function to handle the messages and calling the model
const sendMessage = async (message) => {
    addMessage(message, 'user', '../static/user.png');

    // Add animations
    const loadingElement = document.createElement('div');
    const loadingTextElement = document.createElement('p');
    loadingElement.className = 'loading-animation';
    loadingTextElement.className = 'loading-text';
    loadingTextElement.innerText = 'Loading....please wait';
    messageContainer.appendChild(loadingElement);
    messageContainer.appendChild(loadingTextElement);

    const res = await makePostRequest(message, selectedModel);

    const loadanimation = document.querySelector('.loading-animation');
    const loadtxt = document.querySelector('.loading-text');

    if (loadanimation) {
        loadanimation.remove();
    }
    if (loadtxt) {
        loadtxt.remove();
    }

    if (!res) {
        addMessage("Error al conectar con el servidor", 'error', '../static/error.png');
    } else {
        addMessage(res, 'aibot', '../static/agent.png');
    }
};

messageForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const message = messageInput.value.trim();
    if (message !== '') {
        messageInput.value = '';
        sendMessage(message);
    }
});

// Cargar historial al abrir o recargar la página
loadHistory();
