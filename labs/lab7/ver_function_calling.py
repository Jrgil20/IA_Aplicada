# Function calling por dentro.
# Hace a mano, una sola vez, lo que OpenCode hace en cada pregunta,
# e imprime el JSON que va y viene entre el orquestador y el modelo.
#
# Uso: python3 ver_function_calling.py
# Solo usa la biblioteca estándar de Python: no hay que instalar nada.

import json
import os
import shutil
import urllib.request
from pathlib import Path

URL = os.getenv("LLM_URL", "http://localhost:8080/v1")
MODELO = os.getenv("LLM_MODELO", "modelo-local")  # con un solo modelo cargado, llama-server no valida el nombre


def llamar_modelo(cuerpo):
    peticion = urllib.request.Request(
        f"{URL}/chat/completions",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=120) as r:
        return json.load(r)


def mostrar(titulo, datos):
    print(f"\n===== {titulo} =====")
    print(json.dumps(datos, indent=2, ensure_ascii=False))


# La función real: el modelo nunca ve este código
def espacio_disco(ruta="~"):
    uso = shutil.disk_usage(Path(ruta).expanduser())
    return {"ruta": ruta, "total_gb": round(uso.total / 1e9, 1), "libre_gb": round(uso.free / 1e9, 1)}


# El esquema: es lo único que el modelo sabe de la función
HERRAMIENTAS = [{
    "type": "function",
    "function": {
        "name": "espacio_disco",
        "description": "Devuelve el espacio total y libre, en GB, del disco que contiene una ruta.",
        "parameters": {
            "type": "object",
            "properties": {"ruta": {"type": "string", "description": "Ruta a revisar, por ejemplo ~ o /mnt/nas"}},
            "required": ["ruta"],
        },
    },
}]

mensajes = [
    {"role": "system", "content": "Eres el asistente del laboratorio de IA de la UCAB. Respondes en español y en pocas líneas."},
    {"role": "user", "content": "¿Cuánto espacio libre queda en el disco de mi carpeta personal?"},
]

# 1. El orquestador le envía al modelo la conversación y las herramientas
cuerpo = {"model": MODELO, "messages": mensajes, "tools": HERRAMIENTAS}
mostrar("1. El orquestador envía al modelo", cuerpo)

# 2. El modelo responde: texto o un pedido de herramienta
respuesta = llamar_modelo(cuerpo)
mensaje = respuesta["choices"][0]["message"]
mostrar("2. El modelo responde (finish_reason: " + str(respuesta["choices"][0].get("finish_reason")) + ")", mensaje)

if not mensaje.get("tool_calls"):
    print("\nEl modelo no pidió ninguna herramienta. Revisen que llama-server tenga --jinja.")
    raise SystemExit

# 3. El orquestador ejecuta cada pedido y prepara el resultado
mensajes.append({"role": "assistant", "content": mensaje.get("content") or "", "tool_calls": mensaje["tool_calls"]})
for llamada in mensaje["tool_calls"]:
    argumentos = json.loads(llamada["function"]["arguments"] or "{}")
    resultado = espacio_disco(**argumentos)
    mensaje_tool = {"role": "tool", "tool_call_id": llamada["id"], "content": json.dumps(resultado, ensure_ascii=False)}
    mensajes.append(mensaje_tool)
    mostrar(f"3. El orquestador ejecuta {llamada['function']['name']}({argumentos}) y devuelve", mensaje_tool)

# 4. Segunda llamada: el modelo redacta la respuesta con el dato real
respuesta = llamar_modelo({"model": MODELO, "messages": mensajes, "tools": HERRAMIENTAS})
final = respuesta["choices"][0]
mostrar("4. Respuesta final (finish_reason: " + str(final.get("finish_reason")) + ")", final["message"])
