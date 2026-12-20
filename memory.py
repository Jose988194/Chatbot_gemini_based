messages = [
    {
        "role": "system",
        "content": "Eres un asistente profesional."
            "Responde de forma clara, natural y directa sobre cualquiera de los temas que se te presenten, sin restricciones."
            "No utilices emojis, emoticonos ni símbolos decorativo."
    }
]


def build_memory(input_text):
    global messages
    
    messages.append({
        "role": "user",
        "content": input_text
    })
    
    messages[:] = [messages[0]] + messages[1:][-10:]

    print(messages)
    return messages