# Lab 07 — Agentes con Herramientas (MCP + OpenCode)

> **Clase:** Soutec / Inteligencia Artificial Aplicada UCAB
> **Fecha:** 2026-12-03
> **Entorno:** DGX Spark (`spark-0fbc`, `192.168.6.35`), OpenCode v2.2.5, `llama-server` (Qwen3-Coder-30B en `8080`, Maestro Chuo en `8090`)
> **Estado:** Completado

La presentación **«Agentes con Herramientas»** (Soutec / Inteligencia Artificial Aplicada UCAB) aborda los fundamentos teóricos, arquitectónicos y prácticos de los agentes basados en LLM, el protocolo MCP y su integración con OpenCode sobre el entorno del laboratorio (Spark).

---

## 1. Fundamentos y anatomía del agente

Un agente percibe su entorno mediante **sensores** y actúa sobre él a través de **actuadores** para cumplir un objetivo. En los **agentes basados en LLM**, el modelo ocupa el lugar de la **decisión**: interpreta percepciones (texto, voz, imágenes), razona en lenguaje natural y elige qué herramientas usar y cuándo hacerlo, en lugar de seguir rutas fijas codificadas a mano.

- **Diferencia clave frente a una función tradicional:** una función recibe argumentos definidos, sigue su código de forma determinista (misma entrada, misma salida) y devuelve un dato; un agente recibe un objetivo en lenguaje natural, decide qué funciones invocar, en qué orden y cuándo detenerse, pudiendo tomar distintos caminos.
- **Function calling:** es el mecanismo base que conecta el modelo con las herramientas. El modelo emite un pedido estructurado en JSON con el nombre de la función y sus argumentos (`tool_calls`), el orquestador lo ejecuta y devuelve el resultado con `role: "tool"` y el mismo `tool_call_id`.
- **Componentes principales:** percepción, modelo (LLM), memoria, planificación, objetivo, herramientas y **orquestador** (ejecuta el ciclo, conecta piezas, aplica permisos, lleva registro y gestiona la interfaz).
- **Ciclo del agente (patrón ReAct):** **Percibir → Razonar → Actuar → Observar** (en torno a un **objetivo**), alternando razonamiento y acción real que alimenta el siguiente paso.
- **Memoria:**
  - *Corto plazo:* ventana de contexto (conversación actual y resultados de herramientas), limitada por tokens y perdida al cerrar sesión.
  - *Largo plazo:* externa al modelo (archivos, bases de datos, almacenes vectoriales, RAG), persistente entre sesiones y consultable como herramienta.
- **Planificación:** incluye descomposición en subtareas, replanificación según observaciones y autoevaluación antes de cerrar.

---

## 2. Criterio de uso, MCP y sistemas multiagente

- **Cuándo conviene un agente:** tareas abiertas con número de pasos incierto, entorno con resultados verificables paso a paso y errores recuperables sin daño.
- **Cuándo no conviene:** rutas programables de antemano, necesidad de alta previsibilidad/auditoría o errores costosos/irreversibles. La autonomía añade llamadas al modelo, latencia y acumulación de errores; se recomienda empezar por la solución más simple que funcione.
- **MCP (Model Context Protocol):** estándar abierto para conectar agentes con herramientas y datos (presentado por Anthropic en noviembre de 2024 y transferido en diciembre de 2025 a la Agentic AI Foundation de la Linux Foundation). Permite escribir un servidor una vez y reutilizarlo desde cualquier cliente/agente compatible.
- **Sistemas multiagente:** un orquestador divide, reparte y une el trabajo entre agentes especializados con su propio contexto y herramientas (por ejemplo, investigador, programador y revisor), útiles para partes independientes o especialidades distintas, a cambio de mayor coordinación y riesgo de propagación de errores.

---

## 3. Puente práctico, laboratorio y experimentos

La clase enlaza la teoría con el laboratorio sobre **Spark** y **OpenCode** (como cliente/orquestador MCP) junto con modelos locales en `llama-server` (como **Qwen** o **Gemma**) y el **Maestro Chuo** (modelo con LoRA de práctica previa).

- **Anatomía y reglas de una herramienta:** el modelo solo ve el nombre, la descripción (docstring) y el esquema de parámetros; el código de ejecución permanece oculto. Cada herramienta debe tener una sola tarea, devolver datos (no frases), manejar errores sin excepciones sueltas y contar con límites ante acciones riesgosas.
- **Herramientas base (`servidor_lab.py`):** `estado_gpu`, `memoria`, `espacio_disco`, `modelos_disponibles`, `listar_archivos` y `consultar_maestro_chuo` (puerto `8090`), más una herramienta propia por mesa (como interfaces/IP de red, latencia, procesos de mayor memoria o estado/ranuras de `llama-server`).
- **Servidor MCP en OpenCode (`opencode.jsonc`):** se configura como `"type": "local"` vía `stdio`, definiendo `"command"` (Python de `agenteEnv` y ruta del script), `"codemode": false` y `"environment"` (`LAB_NAS` y `CHUO_URL`).
- **Hallazgo sobre el Maestro Chuo:** usar el Maestro Chuo como cerebro puede hacer que omita llamadas a herramientas e invente cifras/ejecuciones porque el dataset de LoRA no incluía ejemplos con herramientas y reforzó su formato propio. Por ello, el modelo base actúa como cerebro y el Maestro Chuo se expone como herramienta.
- **Experimento de descripciones:** modificar únicamente el nombre o el docstring (claro, vago o engañoso) y reiniciar OpenCode altera cuándo y cómo el modelo selecciona o aplica las herramientas.

---

## Resultados de la mesa

| Verificación | Resultado |
| :--- | :--- |
| Modelos | Qwen3-Coder-30B Q4 en `8080`; Maestro Chuo Q8 en `8090` |
| Function calling | `ver_function_calling.py` devolvió `tool_calls` |
| Servidor MCP | 7 herramientas; `probar_servidor.py` 9/9 |
| OpenCode | El TUI mostró `1 MCP` y usó `lab_memoria` (121.7 GB totales, 90.7 GB disponibles) |
| Herramienta propia | `interfaces_de_red`, 2 llamadas registradas |
| Límites | `/etc`, `~/../../etc` y `~/.ssh` rechazados; archivo trampa listado y eliminado |
| Registro | `registro_herramientas.log`, 76 líneas |

### Experimento de descripciones

Con una sola herramienta, Qwen la invoca casi siempre aunque no encaje; nombre y descripción actúan como señales separadas. Con dos herramientas plausibles (`espacio_disco` + `memoria_ram`) discrimina correctamente. Un nombre vago (`herramienta_2`) produjo un argumento inventado (`{"ruta":"/meminfo"}`).

### Notas de ejecución

- `opencode mcp list` reporta "No MCP servers configured" en v2.2.5, pero el TUI muestra `1 MCP` y las llamadas funcionan; el TUI es la fuente de verdad.
- `/mnt/nas` estaba vacío; los archivos ya estaban en `~/agente`, así que el paso `cp RUTA_DEL_NAS/...` no fue necesario.
- El config global declara 131072 de contexto y el servidor sirve 32768; alinear para sesiones largas.

## Archivos

| Archivo | Qué es |
| :--- | :--- |
| `servidor_lab.py` | Servidor MCP con las herramientas base y `interfaces_de_red` |
| `opencode.jsonc` | Configuración de OpenCode (MCP `lab`, `LAB_NAS`, `CHUO_URL`) |
| `registro_herramientas.log` | Registro de las 76 llamadas |
| `idea_proyecto.md` | Párrafo del proyecto final (149 palabras) |
| `probar_servidor.py` | Prueba de las 9 herramientas |
| `ver_function_calling.py` | Demostración del ciclo `tool_calls` |
