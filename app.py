import json
import os
import re
import unicodedata
from typing import Dict, Any, Tuple, Optional

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_FILE = os.path.join(BASE_DIR, "conocimiento.json")
UI_FILE = os.path.join(BASE_DIR, "interfaz.json")

app = FastAPI(title="Chat con Adquisición de Conocimiento")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


# ---------------------------------------------------------
# Utilidades
# ---------------------------------------------------------
def cargar_json(ruta: str, valor_por_defecto: Dict[str, Any]) -> Dict[str, Any]:
    if not os.path.exists(ruta):
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(valor_por_defecto, archivo, ensure_ascii=False, indent=4)
        return valor_por_defecto

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (json.JSONDecodeError, OSError):
        return valor_por_defecto


def corregir_signos_pregunta(texto: str) -> str:
    texto = re.sub(r"\s+", " ", texto).strip()

    if not texto:
        return texto

    partes = re.split(r"(\?)", texto)
    resultado = []
    actual = ""

    for parte in partes:
        actual += parte

        if parte == "?":
            segmento = actual.strip()

            # Si ya tiene signo de apertura, se deja igual
            if "¿" not in segmento:
                # Si hay algo como: "pero, por que?"
                # lo convierte a: "pero, ¿por que?"
                coincidencia = re.search(r'([,;:.!\n]\s*)([^,;:.!\n?]+)\?$', segmento)

                if coincidencia:
                    prefijo = segmento[:coincidencia.start(2)]
                    pregunta = coincidencia.group(2).strip()
                    segmento = f"{prefijo}¿{pregunta}?"
                else:
                    # Caso normal: "como estas?" -> "¿como estas?"
                    segmento = "¿" + segmento

            resultado.append(segmento)
            actual = ""

    if actual.strip():
        resultado.append(actual.strip())

    texto_corregido = " ".join(resultado)
    texto_corregido = re.sub(r"\s+", " ", texto_corregido).strip()
    return texto_corregido


def normalizar_texto(texto: str) -> str:
    texto = corregir_signos_pregunta(texto)
    texto = texto.lower().strip()

    # Quitar acentos
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")

    # Quitar signos de pregunta/exclamación para comparar
    texto = re.sub(r"[¿?¡!]", "", texto)

    # Dejar solo letras, números y espacios
    texto = re.sub(r"[^a-z0-9\s]", "", texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto


def cargar_conocimiento() -> Dict[str, str]:
    base_inicial = {
        "Hola": "¡Hola! ¿Cómo estás?",
        "¿Cómo estás?": "Estoy bien, gracias. ¿Y tú cómo estás?",
        "¿De qué te gustaría hablar?": "Podemos hablar de escuela, tecnología, videojuegos o de cualquier tema que quieras."
    }
    return cargar_json(KNOWLEDGE_FILE, base_inicial)


def guardar_conocimiento(conocimiento: Dict[str, str]) -> None:
    with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as archivo:
        json.dump(conocimiento, archivo, ensure_ascii=False, indent=4)


def cargar_interfaz() -> Dict[str, str]:
    interfaz_inicial = {
        "titulo": "Chat con adquisición de conocimiento",
        "subtitulo": "Si el sistema no sabe una respuesta, te la pide y la aprende.",
        "mensaje_aprendizaje": "No encontré una respuesta exacta para eso. ¿Qué debería responder cuando me pregunten eso?",
        "mensaje_guardado": "¡Gracias! Ya aprendí esa respuesta y la guardaré para la próxima vez.",
        "placeholder": "Escribe tu mensaje aquí...",
        "boton_enviar": "Enviar",
        "boton_guardar": "Guardar conocimiento"
    }
    return cargar_json(UI_FILE, interfaz_inicial)


def buscar_respuesta(mensaje_usuario: str, conocimiento: Dict[str, str]) -> Tuple[Optional[str], Optional[str]]:
    mensaje_normalizado = normalizar_texto(mensaje_usuario)

    for pregunta_guardada, respuesta in conocimiento.items():
        if normalizar_texto(pregunta_guardada) == mensaje_normalizado:
            return pregunta_guardada, respuesta

    return None, None


# ---------------------------------------------------------
# Rutas
# ---------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    interfaz = cargar_interfaz()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "ui": interfaz,
        },
    )


@app.post("/chat")
def chatear(mensaje: str = Form(...)):
    interfaz = cargar_interfaz()
    conocimiento = cargar_conocimiento()

    mensaje_original = mensaje.strip()
    mensaje_corregido = corregir_signos_pregunta(mensaje_original)
    mensaje_normalizado = normalizar_texto(mensaje_original)

    if not mensaje_normalizado:
        return JSONResponse({
            "tipo": "error",
            "respuesta": "Por favor escribe un mensaje válido.",
        })

    pregunta_encontrada, respuesta_encontrada = buscar_respuesta(mensaje_original, conocimiento)

    if pregunta_encontrada is not None:
        return JSONResponse({
            "tipo": "respuesta",
            "pregunta": mensaje_corregido,
            "respuesta": respuesta_encontrada,
        })

    return JSONResponse({
        "tipo": "aprender",
        "pregunta_original": mensaje_corregido,
        "pregunta_normalizada": mensaje_normalizado,
        "respuesta": interfaz["mensaje_aprendizaje"],
    })


@app.post("/aprender")
def aprender(pregunta: str = Form(...), respuesta_nueva: str = Form(...)):
    interfaz = cargar_interfaz()
    conocimiento = cargar_conocimiento()

    pregunta_corregida = corregir_signos_pregunta(pregunta)
    pregunta_normalizada = normalizar_texto(pregunta_corregida)
    respuesta_nueva = respuesta_nueva.strip()

    if not pregunta_normalizada or not respuesta_nueva:
        return JSONResponse({
            "tipo": "error",
            "respuesta": "La pregunta y la respuesta deben contener texto.",
        })

    pregunta_existente, _ = buscar_respuesta(pregunta_corregida, conocimiento)

    if pregunta_existente is not None:
        conocimiento[pregunta_existente] = respuesta_nueva
    else:
        conocimiento[pregunta_corregida] = respuesta_nueva

    guardar_conocimiento(conocimiento)

    return JSONResponse({
        "tipo": "guardado",
        "respuesta": interfaz["mensaje_guardado"],
        "pregunta": pregunta_corregida,
        "nueva_respuesta": respuesta_nueva,
    })