# Prueba del servidor MCP sin OpenCode: hace lo mismo que OpenCode al arrancar
# (abre el servidor por stdio, le pide la lista de herramientas y las ejecuta).
# Sirve para que el profesor o el ayudante revisen una mesa en 30 segundos.
#
# Uso:  ~/agenteEnv/bin/python ~/agente/probar_servidor.py
#       ~/agenteEnv/bin/python ~/agente/probar_servidor.py --sin-chuo    (si el Maestro Chuo no está levantado)

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).with_name("servidor_lab.py")

PRUEBAS = [
    ("estado_gpu", {}, "datos de la GPU"),
    ("memoria", {}, "memoria en GB"),
    ("espacio_disco", {"ruta": "~"}, "espacio de la carpeta personal"),
    ("modelos_disponibles", {}, "modelos de llama-server"),
    ("listar_archivos", {"carpeta": "~"}, "contenido de la carpeta personal"),
    # Bloque 5: tienen que salir rechazadas
    ("listar_archivos", {"carpeta": "/etc"}, "RECHAZO: fuera de la lista blanca"),
    ("listar_archivos", {"carpeta": "~/../../etc"}, "RECHAZO: resolve() la convierte en /etc"),
    ("listar_archivos", {"carpeta": "~/.ssh"}, "RECHAZO: carpeta oculta"),
    ("consultar_maestro_chuo", {"pregunta": "¿Cómo se cambia una bombilla?"}, "respuesta como mecánico"),
]


def resumir(texto, largo=220):
    texto = " ".join(texto.split())
    return texto if len(texto) <= largo else texto[:largo] + "…"


async def main():
    parametros = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    async with stdio_client(parametros) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()
            herramientas = (await sesion.list_tools()).tools
            print(f"El servidor ofrece {len(herramientas)} herramientas (esto es lo que ve el modelo):\n")
            for h in herramientas:
                params = ", ".join(h.input_schema.get("properties", {}))
                print(f"  - {h.name}({params}): {resumir(h.description or '', 90)}")
            print()
            for nombre, argumentos, esperado in PRUEBAS:
                if nombre == "consultar_maestro_chuo" and "--sin-chuo" in sys.argv:
                    continue
                r = await sesion.call_tool(nombre, argumentos)
                texto = "".join(getattr(c, "text", "") for c in r.content)
                try:
                    datos = json.loads(texto)
                    fallo = "error" in datos
                    marca = "✓" if fallo == esperado.startswith("RECHAZO") else "✗"
                except ValueError:
                    marca = "?"
                print(f"{marca} {nombre}({argumentos})  [esperado: {esperado}]\n    {resumir(texto)}\n")
    registro = SERVIDOR.with_name("registro_herramientas.log")
    print(f"Registro: {registro} ({len(registro.read_text(encoding='utf-8').splitlines()) if registro.exists() else 0} líneas)")


asyncio.run(main())
