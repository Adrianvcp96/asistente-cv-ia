import anthropic

client = anthropic.Anthropic()

def analizar_compatibilidad(cv, puesto):
    respuesta = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system="Eres un experto en recursos humanos y selección de personal.",
        messages=[{
            "role": "user",
            "content": f"""Analiza qué tan compatible es este CV con el puesto.

CV:
{cv}

Puesto:
{puesto}

Responde con:
1. Puntuación de compatibilidad (0-100)
2. Fortalezas del candidato para este puesto
3. Brechas o áreas de mejora
"""
        }]
    )
    return respuesta.content[0].text

def generar_preguntas(cv, puesto):
    respuesta = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system="Eres un entrevistador experto. Genera preguntas relevantes y desafiantes.",
        messages=[{
            "role": "user",
            "content": f"""Genera 5 preguntas de entrevista personalizadas para este candidato y puesto.

CV:
{cv}

Puesto:
{puesto}

Las preguntas deben explorar tanto sus fortalezas como sus brechas."""
        }]
    )
    return respuesta.content[0].text

def evaluar_respuesta(pregunta, respuesta_candidato, puesto):
    respuesta = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system="Eres un coach de entrevistas. Da feedback constructivo y específico.",
        messages=[{
            "role": "user",
            "content": f"""Evalúa esta respuesta de entrevista.

Puesto: {puesto}
Pregunta: {pregunta}
Respuesta del candidato: {respuesta_candidato}

Da feedback sobre:
1. Qué estuvo bien
2. Qué mejorar
3. Cómo reformularla de forma más efectiva"""
        }]
    )
    return respuesta.content[0].text

def main():
    print("=== ASISTENTE DE CV Y ENTREVISTAS ===\n")
    
    print("Pega tu CV (termina con una línea que diga FIN):")
    lineas = []
    while True:
        linea = input()
        if linea == "FIN":
            break
        lineas.append(linea)
    cv = "\n".join(lineas)
    
    print("\nDescribe el puesto al que aplicas:")
    puesto = input()
    
    print("\nAnalizando tu perfil...\n")
    print("=== ANÁLISIS DE COMPATIBILIDAD ===")
    print(analizar_compatibilidad(cv, puesto))
    
    print("\n=== PREGUNTAS DE ENTREVISTA ===")
    preguntas_texto = generar_preguntas(cv, puesto)
    print(preguntas_texto)
    
    print("\n¿Quieres practicar respondiendo las preguntas? (s/n)")
    if input().lower() == "s":
        preguntas = [l for l in preguntas_texto.split("\n") if l.strip() and l[0].isdigit()]
        
        for pregunta in preguntas[:3]:  # practicamos con las primeras 3
            print(f"\n{pregunta}")
            print("Tu respuesta:")
            respuesta_candidato = input()
            
            print("\nFeedback:")
            print(evaluar_respuesta(pregunta, respuesta_candidato, puesto))

if __name__ == "__main__":
    main()