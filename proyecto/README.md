# Proyecto Final — Integrador

> **Materia:** Inteligencia Artificial Aplicada — UCAB
> **Entorno de demostración:** NVIDIA DGX Spark (`spark-0fbc`, `192.168.6.35`)
> **Estado:** definición inicial (2026-12-03)
> **Idea base:** asistente local para un taller mecánico pequeño.

## Objetivo

Resolver un problema real integrando los **seis pilares obligatorios** en una arquitectura real, justificable y verificable en vivo sobre la Spark.

## Los seis pilares

| # | Pilar | Implementación propuesta |
| :-- | :--- | :--- |
| 01 | Infraestructura | `llama-server` local en la Spark; Qwen3-Coder-30B Q4 como cerebro en `8080`. |
| 02 | Multimodal | Gemma-3-4B VLM + `mmproj` en `8084`; herramienta `ver_imagen` para fotos de repuestos o facturas. |
| 03 | Herramientas | Servidor MCP con inventario, citas, proveedores y documentos; lista blanca y auditoría. |
| 04 | Memoria | RAG sobre manuales, facturas y políticas; índice BM25 y herramienta `buscar_documentos`. |
| 05 | Fine-tuning | LoRA de dominio (tono y formato de taller) con receta corregida; evaluación antes/después. |
| 06 | Ciberseguridad | OWASP LLM Top 10; anti-prompt-injection, mínimo privilegio, filtrado y auditoría. |

## Documentación

- [Requisitos](./docs/requirements.md)
- [Idea inicial](./docs/idea.md)
- [Arquitectura](./docs/architecture.md)
- [Plan de trabajo](./docs/plan.md)
- [Decisiones y preguntas abiertas](./docs/decisions.md)

## Estado

- [x] Requisitos transcritos
- [x] Idea inicial y arquitectura propuesta
- [ ] Confirmar dominio, equipo, fecha y puertos con el profesor
- [ ] Implementar y verificar los seis pilares
- [ ] Ensayo de demostración en vivo

## Convenciones

- Documentación en español (idioma de la materia); código, comentarios y commits en inglés.
- Solo cifras medidas y atribuidas; no inventar métricas.
- No asumir que los puertos, claims o scripts de `proyecto-personal/` (Edge Clean Copilot) aplican aquí; el servidor MCP del lab 07 sí es una base válida.
