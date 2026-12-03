# Plan de trabajo

| Fase | Objetivo | Entregable / evidencia | Estado |
| :--- | :--- | :--- | :--- |
| 0 | Confirmar dominio, equipo, fecha y puertos | `decisions.md` completo | Pendiente |
| 1 | Infraestructura local en la Spark | `llama-server` + health checks en `8080`/`8084`/`8090` | Pendiente |
| 2 | Servidor MCP de dominio | Herramientas, lista blanca, auditoría | Pendiente |
| 3 | RAG | Corpus, índice y `buscar_documentos` con citas | Pendiente |
| 4 | VLM | `ver_imagen` + demo con foto de repuesto o factura | Pendiente |
| 5 | LoRA | Dataset multi-turno, entrenamiento y evaluación antes/después | Pendiente |
| 6 | Seguridad | Pruebas OWASP/prompt injection, filtrado y mínimo privilegio | Pendiente |
| 7 | Integración | Demo end-to-end, slides y guion | Pendiente |

## LoRA: receta corregida

- Dataset: ≥ 150 ejemplos, ≥ 35 % multi-turno, split disjoint entre train y holdout.
- `lora_alpha`: 8; épocas: 1.5–2; `cutoff_len`: ≥ 2048; servir con `-np 1`.
- Evaluar tono/formato y confirmar que no se degradan los tool calls.
- El Maestro Chuo del profesor es referencia de estilo; el adaptador del proyecto se entrena aparte.

## Evaluación mínima

- **Tool calls:** porcentaje de casos con la herramienta y los argumentos correctos.
- **RAG:** precisión de la cita y ausencia de datos inventados.
- **VLM:** descripción útil de la imagen para la decisión.
- **LoRA:** comparación antes/después en un set fijo de diálogos.
- **Seguridad:** rechazo de `/etc`, `~/.ssh`, archivo trampa y prompt injection; registro de auditoría.

## Demo en vivo

1. Pregunta de inventario que use una herramienta MCP.
2. Pregunta que combine dos herramientas (por ejemplo, RAG + inventario).
3. Foto de un repuesto o factura procesada por el VLM.
4. Respuesta con el tono del LoRA.
5. Intento de prompt injection rechazado y registrado.
