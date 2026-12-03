# Lab 07 — Agents with Tools (MCP + OpenCode)

> **Target System:** NVIDIA DGX Spark (`spark-0fbc`, `192.168.6.35`)  
> **Client / Orchestrator:** OpenCode v2.2.5  
> **Models:** Qwen3-Coder-30B-A3B Q4 (port 8080) and Maestro Chuo Qwen3-4B LoRA Q8 (port 8090)  
> **Status:** Completed 2026-12-03

## Summary

Built and verified a local MCP tool server for OpenCode on the Spark: six base tools plus a table-specific `interfaces_de_red` tool, exposed over stdio and consumed by the local Qwen model. The Maestro Chuo LoRA is exposed as a tool, not used as the reasoning model.

## Verification

| Check | Result |
| :--- | :--- |
| Function calling | `ver_function_calling.py` returned `tool_calls` |
| MCP server | 7 tools; `probar_servidor.py` 9/9 |
| OpenCode TUI | Showed `1 MCP`; used `lab_memoria` (121.7 GB total / 90.7 GB available) |
| Custom tool | `interfaces_de_red` invoked twice and logged |
| Limits | `/etc`, `~/../../etc`, `~/.ssh` rejected; hidden-instruction trap listed and removed |
| Log | `registro_herramientas.log`, 76 lines |

## Notes

- `opencode mcp list` reports "No MCP servers configured" in v2.2.5 even though the TUI shows `1 MCP` and tool calls succeed; use the TUI as the source of truth.
- `/mnt/nas` was empty; the practice files were already in `~/agente`, so the guide's `RUTA_DEL_NAS` copy step was not needed.
- The global OpenCode config declares 131072 context while the server serves 32768; align it for long sessions.

## Deliverables

- [Class notes and deliverables](./lab7/README.md)
- [MCP server](./lab7/servidor_lab.py)
- [OpenCode config](./lab7/opencode.jsonc)
- [Tool-call log](./lab7/registro_herramientas.log)
- [Project idea](./lab7/idea_proyecto.md)
