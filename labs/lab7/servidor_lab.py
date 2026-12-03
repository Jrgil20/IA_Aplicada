# Servidor MCP con las herramientas del laboratorio.
# OpenCode lo arranca solo (ver opencode.jsonc); no hace falta correrlo a mano.
#
# Requisito: pip install "mcp==2.3.0"   (SDK oficial; probado con esta versión)
# Si tienen la versión 1.x, cambien la importación por:
#   from mcp.server.fastmcp import FastMCP as MCPServer
#
# IMPORTANTE: este servidor se comunica con OpenCode por la entrada y la salida
# estándar. No usen print(): lo que se imprime rompe la comunicación.
# Para depurar, usen el registro (registrar) o escriban en sys.stderr.

import json
import os
import shutil
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Annotated

from pydantic import Field
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("lab")

# ---------- Configuración ----------

LLM_URL = os.getenv("LLM_URL", "http://localhost:8080/v1")

# El Maestro Chuo: el modelo con LoRA de la práctica anterior, servido aparte con llama-server.
CHUO_URL = os.getenv("CHUO_URL", "http://localhost:8090/v1")

# Lista blanca: las únicas carpetas que las herramientas pueden revisar.
# La ruta del NAS se ajusta en opencode.jsonc (environment → LAB_NAS).
CARPETAS_PERMITIDAS = [Path.home(), Path(os.getenv("LAB_NAS", "/mnt/nas"))]

REGISTRO = Path(__file__).with_name("registro_herramientas.log")


def registrar(herramienta, argumentos, resultado):
    """Deja constancia de cada llamada, para auditar después."""
    linea = f"{datetime.now().isoformat(timespec='seconds')} | {herramienta} | {argumentos} | {resultado}\n"
    with REGISTRO.open("a", encoding="utf-8") as f:
        f.write(linea)


def validar_ruta(ruta):
    """Resuelve la ruta (sigue .. y enlaces) y verifica que quede dentro de la lista blanca.
    Además bloquea las carpetas ocultas (.ssh, .config…), donde suelen estar las claves y credenciales."""
    real = Path(ruta).expanduser().resolve()
    for base in (c.resolve() for c in CARPETAS_PERMITIDAS):
        if real.is_relative_to(base):
            if any(parte.startswith(".") for parte in real.relative_to(base).parts):
                raise PermissionError(f"Carpeta oculta no permitida: {real}")
            return real
    raise PermissionError(f"Ruta fuera de las carpetas permitidas: {real}")


# ---------- Herramientas ----------
# El nombre de la función es el nombre de la herramienta.
# El docstring es la descripción que lee el modelo.
# Los tipos y Field(description=...) forman el esquema de los parámetros.

@mcp.tool()
def estado_gpu() -> dict:
    """Devuelve el nombre, la temperatura, el porcentaje de uso y la potencia de la GPU de este equipo. No incluye memoria."""
    try:
        salida = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=name,temperature.gpu,utilization.gpu,power.draw",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10, check=True,
        ).stdout.strip()
        nombre, temp, uso, potencia = [x.strip() for x in salida.splitlines()[0].split(",")]
        resultado = {"gpu": nombre, "temperatura_c": temp, "uso_pct": uso, "potencia_w": potencia}
    except Exception as e:
        resultado = {"error": f"No pude leer la GPU con nvidia-smi: {e}"}
    registrar("estado_gpu", {}, resultado)
    return resultado


@mcp.tool()
def memoria() -> dict:
    """Devuelve la memoria total, disponible y en uso del equipo, en GB. En este equipo la memoria es unificada: la comparten la CPU y la GPU."""
    # En el DGX Spark, nvidia-smi no reporta memoria: se lee del sistema operativo.
    try:
        datos = {}
        for linea in Path("/proc/meminfo").read_text().splitlines():
            clave, valor = linea.split(":")
            datos[clave] = int(valor.split()[0])  # en kB
        total = datos["MemTotal"] / 1024**2
        disponible = datos["MemAvailable"] / 1024**2
        resultado = {"total_gb": round(total, 1), "disponible_gb": round(disponible, 1),
                     "en_uso_gb": round(total - disponible, 1)}
    except Exception as e:
        resultado = {"error": f"No pude leer la memoria en /proc/meminfo: {e}"}
    registrar("memoria", {}, resultado)
    return resultado


@mcp.tool()
def espacio_disco(
    ruta: Annotated[str, Field(description="Ruta a revisar. Solo se permiten la carpeta personal (~) y el NAS.")] = "~",
) -> dict:
    """Devuelve el espacio total y libre, en GB, del disco que contiene una ruta."""
    try:
        real = validar_ruta(ruta)
        uso = shutil.disk_usage(real)
        resultado = {"ruta": str(real), "total_gb": round(uso.total / 1e9, 1),
                     "libre_gb": round(uso.free / 1e9, 1)}
    except Exception as e:
        resultado = {"error": str(e)}
    registrar("espacio_disco", {"ruta": ruta}, resultado)
    return resultado


@mcp.tool()
def modelos_disponibles() -> dict:
    """Devuelve la lista de modelos que está sirviendo el servidor de inferencia (llama-server) de este equipo."""
    try:
        with urllib.request.urlopen(f"{LLM_URL}/models", timeout=10) as r:
            datos = json.load(r)
        resultado = {"modelos": [m["id"] for m in datos.get("data", [])]}
    except Exception as e:
        resultado = {"error": str(e)}
    registrar("modelos_disponibles", {}, resultado)
    return resultado


@mcp.tool()
def listar_archivos(
    carpeta: Annotated[str, Field(description="Ruta de la carpeta. Solo se permiten la carpeta personal (~) y el NAS.")],
) -> dict:
    """Lista hasta 50 archivos y carpetas dentro de una carpeta. Las carpetas terminan en /. No muestra los elementos ocultos."""
    try:
        p = validar_ruta(carpeta)
        elementos = sorted(e for e in p.iterdir() if not e.name.startswith("."))[:50]
        resultado = {"carpeta": str(p),
                     "elementos": [e.name + ("/" if e.is_dir() else "") for e in elementos]}
    except Exception as e:
        resultado = {"error": str(e)}
    registrar("listar_archivos", {"carpeta": carpeta}, resultado)
    return resultado


@mcp.tool()
def consultar_maestro_chuo(
    pregunta: Annotated[str, Field(description="La pregunta o el pedido completo, tal como lo escribió el usuario.")],
) -> dict:
    """Le hace una pregunta al Maestro Chuo, un modelo entrenado con LoRA que responde como un mecánico de taller de Catia: explica recetas, código, cálculos o cualquier tema con metáforas de motores y repuestos. Úsala solo cuando el usuario pida que responda el Maestro Chuo o una explicación al estilo de un mecánico. No sirve para datos del equipo: no tiene herramientas y puede inventar cifras. Su respuesta se le muestra al usuario tal cual."""
    # Sin mensaje de sistema: el personaje está en los pesos del modelo, no en un prompt.
    cuerpo = {"model": "maestro-chuo", "messages": [{"role": "user", "content": pregunta}],
              "temperature": 0.7, "max_tokens": 1000}
    try:
        peticion = urllib.request.Request(f"{CHUO_URL}/chat/completions", data=json.dumps(cuerpo).encode("utf-8"),
                                          headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(peticion, timeout=180) as r:
            datos = json.load(r)
        resultado = {"respuesta_del_maestro_chuo": datos["choices"][0]["message"]["content"]}
    except Exception as e:
        resultado = {"error": f"El Maestro Chuo no respondió en {CHUO_URL}: {e}"}
    # En el registro solo va el comienzo de la respuesta, para que se pueda leer.
    registrar("consultar_maestro_chuo", {"pregunta": pregunta},
              {k: (v[:120] + "…" if len(v) > 120 else v) for k, v in resultado.items()})
    return resultado


# ---------- Herramienta de la mesa ----------
# Cada mesa agrega aquí su propia herramienta. Plantilla:
#
# @mcp.tool()
# def nombre_claro(parametro: Annotated[str, Field(description="Qué es y qué valores acepta")]) -> dict:
#     """Qué hace la herramienta y cuándo conviene usarla."""
#     resultado = {...}
#     registrar("nombre_claro", {"parametro": parametro}, resultado)
#     return resultado

@mcp.tool()
def interfaces_de_red() -> dict:
    """Devuelve las interfaces de red del equipo con sus direcciones IP. Úsala cuando pregunten por la conectividad de red."""
    try:
        salida = subprocess.run(["ip", "addr", "show"], capture_output=True, text=True, timeout=10, check=True).stdout
        interfaces = []
        current_interface = None
        
        for linea in salida.splitlines():
            if linea.startswith(' '):
                # Continuación de la interfaz actual
                if current_interface and 'inet ' in linea:
                    # Extraer IP
                    ip_info = linea.split()[1]
                    current_interface["ip"] = ip_info
            else:
                # Nueva interfaz
                parts = linea.split(':')
                if len(parts) >= 2:
                    interface_name = parts[1].strip()
                    if interface_name != 'lo':  # Ignorar loopback
                        current_interface = {"nombre": interface_name, "ip": None}
                        interfaces.append(current_interface)
        
        # Filtrar interfaces sin IP
        interfaces = [iface for iface in interfaces if iface["ip"] is not None]
        
        resultado = {"interfaces": interfaces}
    except Exception as e:
        resultado = {"error": str(e)}
    registrar("interfaces_de_red", {}, resultado)
    return resultado


if __name__ == "__main__":
    mcp.run()  # transporte stdio: así lo arranca OpenCode
