# Arquitectura propuesta

## Vista general

```mermaid
flowchart LR
    U[Usuario] --> O[OpenCode / orquestador]
    O --> B[Cerebro Qwen3-Coder-30B<br/>8080]
    B -->|tool_calls| M[Servidor MCP]
    M --> INV[Inventario / citas / proveedores]
    M --> RAG[Indice RAG<br/>manuales / facturas]
    M --> VLM[VLM Gemma-3-4B<br/>8084]
    M --> LORA[LoRA de dominio<br/>8090]
    M --> AUD[Auditoria]
    B --> O
```

## Componentes y puertos

| Componente | Tecnología | Puerto | Memoria aprox. | Estado |
| :--- | :--- | :--- | :--- | :--- |
| Cerebro | Qwen3-Coder-30B-A3B Q4_K_M | `8080` | 17.7 GB | Disponible en `/srv/models` |
| VLM | Gemma-3-4B-it Q8_0 + `mmproj` | `8084` | 5.0 GB | Disponible en `~/models/gemma-3-4b-it-GGUF` |
| LoRA de dominio | Qwen3-4B adaptado al taller | `8090` | 4.3 GB | Por entrenar; Chuo del profesor es referencia |
| Servidor MCP | Python 3 estándar + `mcp` | `stdio` | — | Base en `labs/lab7/servidor_lab.py` |
| RAG | BM25 (stdlib) o embeddings | — | — | Por construir con corpus del dominio |

> La Spark tiene 121 GB de memoria unificada; los tres modelos suman ~27 GB más KV cache. Los puertos `8085`/`8086` quedan para el proyecto personal (ECC); no se tocan los procesos de otros tenants.

## Flujo de una consulta

1. El usuario pregunta en OpenCode.
2. El cerebro decide si responde o pide una herramienta (`tool_calls`).
3. El servidor MCP valida la herramienta y los argumentos (lista blanca, permisos).
4. La herramienta consulta inventario, citas, documentos, el VLM o el LoRA.
5. El resultado vuelve al cerebro como `role: "tool"` con el mismo `tool_call_id`.
6. El cerebro redacta la respuesta; la llamada queda en la auditoría.

## Mapeo a los seis pilares

| Pilar | Cómo se cumple | Evidencia |
| :--- | :--- | :--- |
| 01 Infraestructura | `llama-server` local en la Spark; sin APIs externas. | `/v1/models` y health checks en `8080`, `8084`, `8090`. |
| 02 Multimodal | VLM independiente que describe fotos de repuestos o facturas; el cerebro lo invoca como herramienta. | Demo `ver_imagen` con una imagen real. |
| 03 Herramientas | Servidor MCP con herramientas de dominio, lista blanca y auditoría. | `servidor_lab.py` extendido; `registro_herramientas.log`. |
| 04 Memoria | Índice RAG de manuales, facturas y políticas; respuestas con cita. | Consulta con recuperación y cita verificable. |
| 05 Fine-tuning | LoRA entrenado con diálogos multi-turno del taller. | Adaptador, curva de entrenamiento y evaluación antes/después. |
| 06 Ciberseguridad | OWASP LLM Top 10: prompt injection, mínimo privilegio, filtrado y auditoría. | Pruebas de rechazo y archivo trampa documentadas. |

## Seguridad

- **Prompt injection:** delimitar todo contenido no confiable (documentos, nombres de archivos, resultados de herramientas) y no obedecer instrucciones embebidas; probar con un archivo trampa.
- **Mínimo privilegio:** el servidor MCP expone solo las herramientas necesarias; lecturas y escrituras separadas.
- **Lista blanca:** rutas, comandos y acciones permitidas; `resolve()` para bloquear `..`, enlaces y carpetas ocultas.
- **Aprobación humana:** toda escritura (inventario, citas) requiere confirmación explícita.
- **Filtrado de salida:** no devolver secretos, rutas privadas ni comandos peligrosos.
- **Auditoría:** cada llamada queda en `registro_herramientas.log` con fecha, argumentos y resultado.
- **Secretos:** sin API keys en el repositorio; variables de entorno o archivos ignorados.

## Decisiones de diseño

- **Cerebro separado de la persona:** el modelo base decide y llama herramientas; el LoRA de taller se expone como herramienta, no como cerebro. El lab 07 mostró que el LoRA puede omitir tool calls e inventar cifras cuando se usa como razonador.
- **VLM independiente:** Gemma-3-4B en `8084`; el cerebro pide una descripción o extracción y decide con ese texto. No se unifica el VLM con el cerebro.
- **RAG primero BM25:** el lab 5 ya validó BM25 con documentos; embeddings quedan como mejora si el tiempo alcanza.
- **LoRA con receta corregida:** el post-mortem de Yiyo mostró que alpha 16, 3 épocas y `cutoff_len` 1024 degradan el multi-turno. El proyecto usará alpha 8, 1.5–2 épocas, `cutoff_len` ≥ 2048 y al menos 35 % de ejemplos multi-turno.
- **Puertos:** `8080` cerebro, `8084` VLM, `8090` LoRA; confirmar asignación con el profesor antes de la demo.
