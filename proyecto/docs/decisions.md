# Decisiones y preguntas abiertas

> Respuestas propuestas a las preguntas de definición del proyecto final. Lo marcado **por confirmar** depende del equipo y del profesor.

## 1. Problema y dominio

Asistente local para un taller mecánico pequeño: el dueño y sus ayudantes necesitan consultar repuestos, precios, citas y manuales sin depender de internet ni subir datos de clientes a la nube. El dominio es taller mecánico / repuestos; el usuario objetivo es personal no programador.

## 2. Arquitectura de modelos y VRAM

| Modelo | Rol | Puerto | Memoria |
| :--- | :--- | :--- | :--- |
| Qwen3-Coder-30B-A3B Q4_K_M | Cerebro / razonamiento y tool calls | `8080` | 17.7 GB |
| Gemma-3-4B-it Q8_0 + `mmproj` | Visión (repuestos, facturas) | `8084` | 5.0 GB |
| Qwen3-4B + LoRA de taller | Persona / tono y formato | `8090` | 4.3 GB |

La Spark tiene 121 GB de memoria unificada; los tres modelos caben con KV cache. Los puertos `8085`/`8086` son del proyecto personal (ECC) y no se tocan. **Por confirmar:** asignación final de puertos con el profesor.

## 3. Flujo multimodal y VLM

VLM independiente en `8084` (Gemma-3-4B + `mmproj`). El cerebro no carga la imagen: invoca una herramienta `ver_imagen` que envía la foto al VLM y devuelve una descripción o extracción (repuesto, número de factura, estado). Entradas previstas: fotos de repuestos, facturas y documentos de inspección. El Gemma-4-26B descargado en la Spark está truncado y no se usará.

## 4. Herramientas MCP

Herramientas previstas, con lectura y escritura separadas:

- `inventario_consultar` (lectura) y `inventario_actualizar` (escritura con confirmación).
- `citas_consultar` y `citas_crear` (confirmación).
- `proveedores_consultar` (lectura).
- `documentos_buscar` (RAG, lectura).
- `ver_imagen` (VLM, lectura).
- `estado_gpu` y `memoria` (operación).

Todas con lista blanca, validación de argumentos y auditoría. Las escrituras requieren aprobación humana.

## 5. Datos y evaluación de RAG / LoRA

- **RAG:** manuales de repuestos, facturas históricas y políticas del taller (datos ficticios). Índice BM25 primero; embeddings como mejora. Evaluar precisión de la cita y no invención.
- **LoRA:** dataset de diálogos multi-turno del taller, ≥ 150 ejemplos, ≥ 35 % multi-turno, split disjoint. Receta corregida: alpha 8, 1.5–2 épocas, `cutoff_len` ≥ 2048, `-np 1` al servir. Evaluar tono/formato y tool calls antes/después.

## 6. Controles de seguridad (OWASP LLM)

- **Prompt injection:** delimitar contenido no confiable y probar con un archivo cuyo nombre sea una instrucción.
- **Mínimo privilegio:** solo las herramientas necesarias; lecturas y escrituras separadas.
- **Listas blancas:** rutas y acciones permitidas; bloquear `..`, enlaces y carpetas ocultas.
- **Aprobación humana:** escrituras de inventario/citas.
- **Filtrado de salida:** sin secretos, rutas privadas ni comandos peligrosos.
- **Auditoría:** `registro_herramientas.log` con fecha, argumentos y resultado.
- **Secretos:** sin API keys en el repo; variables de entorno o archivos ignorados.

## 7. Equipo, stack y plazos

- **Equipo:** por confirmar (número de integrantes y roles).
- **Stack propuesto:** Python 3 estándar + OpenCode + `llama-server`; TypeScript solo si se necesita una interfaz web.
- **Fecha de demo:** por confirmar con el profesor.

## Preguntas para cerrar

1. ¿El dominio del taller mecánico es el definitivo o el equipo propone otro?
2. ¿Cuántos integrantes y qué fecha de demostración hay?
3. ¿Los puertos `8080`/`8084`/`8090` están disponibles para la demo o el profesor asigna otros?
4. ¿El corpus RAG sale de documentos ficticios del taller o se reutiliza el corpus del lab 5?
5. ¿El LoRA se entrena desde cero con el dataset del taller o se parte del adaptador del lab 6?
