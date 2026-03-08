# Chat con adquisición de conocimiento

Proyecto sencillo en **Python + FastAPI** que cumple con la actividad:

- Tiene **3 líneas precargadas**:
  - Hola
  - ¿Cómo estás?
  - ¿De qué te gustaría hablar?
- Si el usuario pregunta algo nuevo y **no encuentra match perfecto**, el sistema entra en **modo adquisición de conocimiento**.
- En ese modo, le pide al usuario la respuesta correcta y la guarda en la base de conocimiento (`conocimiento.json`).

## Estructura

- `app.py` → lógica principal del chat y rutas del servidor.
- `main.py` → archivo para ejecutar el proyecto fácilmente.
- `conocimiento.json` → base de conocimiento.
- `interfaz.json` → textos de la interfaz.
- `templates/index.html` → interfaz web.
- `requirements.txt` → dependencias.

## Instalación

Abre terminal en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

## Ejecución

Opción 1:

```bash
python main.py
```

Opción 2:

```bash
uvicorn app:app --reload
```

Después abre en tu navegador:

```text
http://127.0.0.1:8000
```

## Cómo funciona

1. El usuario escribe un mensaje.
2. El sistema normaliza el texto:
   - pasa a minúsculas,
   - quita acentos,
   - elimina variaciones simples.
3. Busca si existe una coincidencia exacta en `conocimiento.json`.
4. Si existe, responde.
5. Si no existe, pregunta:
   - **"No encontré una respuesta exacta para eso. ¿Qué debería responder cuando me pregunten eso?"**
6. El usuario escribe la nueva respuesta.
7. El sistema la guarda para futuras conversaciones.

## Idea para explicarlo en exposición

Este proyecto implementa un **módulo de adquisición de conocimiento**. El chatbot inicia con conocimiento precargado, pero cuando encuentra una pregunta desconocida, solicita al usuario la respuesta adecuada y la almacena. De esta manera, el sistema **aprende nuevo conocimiento en tiempo de ejecución** sin necesidad de modificar manualmente el código fuente.

## Ejemplo

- Usuario: `Hola`
- Bot: `¡Hola! ¿Cómo estás?`

- Usuario: `Cuál es tu color favorito?`
- Bot: `No encontré una respuesta exacta para eso. ¿Qué debería responder cuando me pregunten eso?`
- Usuario: `Mi color favorito es el azul.`
- Bot: `¡Gracias! Ya aprendí esa respuesta y la guardaré para la próxima vez.`

Después, si vuelves a preguntar:

- Usuario: `Cuál es tu color favorito?`
- Bot: `Mi color favorito es el azul.`
