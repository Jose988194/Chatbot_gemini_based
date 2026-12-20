let savedpasttext = []
let savedpastresponse = []

// Bring the containers to this script
const messageContainer = document.getElementById("messages-container");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const dropdownButton = document.getElementById("dropdown-button");
const dropdownOptions = document.getElementById("dropdown-options");


let selectedModel = "gemini_flash"; // Default model

// Abrir y cerrar el menú
dropdownButton.addEventListener("click", () => {
    dropdownOptions.classList.toggle("active");
});

async function updateModel(selectedModel) {
    const url = '/current_model';
    const requestBody = {
        model: selectedModel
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

        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}
//Mandamos el modelo al iniciar el servidor
updateModel(selectedModel)

// Seleccionar modelo
dropdownOptions.addEventListener("click", (event) => {
    const option = event.target.closest("button");

    if (!option) return;

    selectedModel = option.dataset.value;

    dropdownButton.innerHTML = `${option.textContent.trim()} <span>▲</span>`;

    dropdownOptions.classList.remove("active");
    console.log("Modelo seleccionado:", selectedModel);
    updateModel(selectedModel)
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

// Create POST function (Fuera y limpia)
async function makePostRequest(msg) {
    const url = '/chatbot';
    const requestBody = {
        prompt: msg,
    };

    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });
        
        const data = await response.text();
        console.log(data);
        return data;
    } catch (error) {
        console.log('Error:', error);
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

    var res = await makePostRequest(message);
    var data = {"response": res};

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
        const responseMessage = data['response'];
        addMessage(responseMessage, 'aibot', '../static/agent.png');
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