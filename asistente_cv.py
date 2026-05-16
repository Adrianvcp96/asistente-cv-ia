import anthropic
import speech_recognition as sr
import pypdf
import os
import re

client = anthropic.Anthropic()
reconocedor = sr.Recognizer()
reconocedor.pause_threshold = 5


def grabar_respuesta():
    with sr.Microphone() as fuente:
        print("  [Ajustando micrófono...]")
        reconocedor.adjust_for_ambient_noise(fuente, duration=1)
        print("  [Habla ahora. Silencio por 5 segundos para terminar]")
        try:
            audio = reconocedor.listen(fuente, timeout=15, phrase_time_limit=60)
        except sr.WaitTimeoutError:
            print("  [No se detectó audio]")
            return None

    print("  [Transcribiendo...]")
    try:
        texto = reconocedor.recognize_google(audio, language="es-ES")
        return texto
    except sr.UnknownValueError:
        print("  [No se pudo entender el audio]")
        return None
    except sr.RequestError:
        print("  [Error al conectar con el servicio de transcripción]")
        return None

def leer_cv():
    print("Pega la ruta de tu CV en PDF o escribe el contenido (termina con FIN):")
    primera_linea = input().strip().strip("'\"")

    if primera_linea.endswith(".pdf") and os.path.exists(primera_linea):
        print("  [Leyendo PDF...]")
        reader = pypdf.PdfReader(primera_linea)
        texto = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
        print(f"  [PDF leído: {len(reader.pages)} páginas]\n")
        return texto

    lineas = [primera_linea]
    while True:
        linea = input()
        if linea == "FIN":
            break
        lineas.append(linea)
    return "\n".join(lineas)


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

IMPORTANTE: Responde ÚNICAMENTE con las 5 preguntas numeradas, sin títulos, sin explicaciones, sin markdown. Formato exacto:
1. [pregunta]
2. [pregunta]
3. [pregunta]
4. [pregunta]
5. [pregunta]"""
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
    
    cv = leer_cv()
    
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
        preguntas = [l.strip() for l in preguntas_texto.split("\n") if re.match(r"^\d+\.", l.strip())]
        
        print("\n¿Cómo quieres responder las preguntas? (1) Hablar  (2) Escribir")
        modo = input().strip()
        usar_audio = modo == "1"

        for pregunta in preguntas[:3]:  # practicamos con las primeras 3
            print(f"\n{pregunta}")

            if usar_audio:
                print("Tu respuesta (audio):")
                respuesta_candidato = grabar_respuesta()
                if not respuesta_candidato:
                    print("  [Cambiando a texto] Tu respuesta:")
                    respuesta_candidato = input()
                else:
                    print(f"  Transcripción: {respuesta_candidato}")
            else:
                print("Tu respuesta:")
                respuesta_candidato = input()

            print("\nFeedback:")
            print(evaluar_respuesta(pregunta, respuesta_candidato, puesto))

if __name__ == "__main__":
    main()