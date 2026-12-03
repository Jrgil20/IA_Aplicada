# AGENTS.md

Guidance for agents working in this repository.

> Source of truth: `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.clinerules` and `GEMINI.md` are symlinks to this file. Edit `AGENTS.md`, never the links.

## Start here

- `python3 proyecto-personal/status.py` — zero-dependency dashboard: dataset split, GGUF, CLI wiring, latest attributed benchmark. It never opens SSH.
- `proyecto-personal/CLAUDE.md` — authoritative guide for the personal project (full command matrix, hexagonal rules, dataset/training/evaluation constraints). `proyecto-personal/` has no `AGENTS.md`, so OpenCode falls back to `CLAUDE.md`; read it before changing the submodule.
- `labs/labN/AGENTS.md` (labs 3–5) — per-lab rules (fixed "today" date, deliverable paths, forbidden actions). Read before running lab code.
- `proyecto/` — chosen course project (DevSecOps Local); read `proyecto/README.md` and `proyecto/docs/`. `proyecto-hardwareguard/` is a paused proposal (documentation only).
- `next-session.md` — completed handoff (marked DONE 2026-11-05); historical, don't restart that work.
- `proyecto-personal/odd/tasks/` — in-flight feature specs and task logs; read the relevant one before resuming.

## OpenCode specifics

- Lab `opencode.json` files (`labs/lab3`, `labs/lab4`, `labs/lab5`) define permission denials, MCP servers and custom agents. OpenCode merges configs from the current directory up to the filesystem root, never downward, so they only apply when the session starts inside `labs/labN/`. Starting at the repo root silently skips them — including lab3's `.env` / `secretos/` read denials.
- There is no root `opencode.json`. Project skills live in `.agents/skills/`; `.atl/` (generated skill registry) and `.claude/` are gitignored — don't commit them.
- Nested instruction files load when their directory is explored; start a new session after editing one so the change applies.

## Repo map

Course repo for UCAB Applied Artificial Intelligence.

- `docs/` — AI-first knowledge base: `playbook/` (product decisions, costs, privacy, hardening, evaluation, production), `dgx/`, `cuda/`, `qlora/`, plus model selection, cost routing, serving and prompt-caching guides.
- `labs/` — seven labs: report `lab-0N.md` plus working dir `labN/` (`datos/`, `scripts/`, `salidas/`). Lab 3/4 gitignore `salidas/*`; lab 5 tracks html/json/md. Don't force-add ignored outputs.
- `proyecto/` — course project submodule: DevSecOps Local (six-pillar integrator, docs in Spanish).
- `proyecto-hardwareguard/` — HardwareGuard AI submodule planned as a reduced-scope PoC after the core DevSecOps deliverable (documentation only today; don't implement until the core is on track).
- `proyecto-personal/` — separate repo (submodule): Edge Clean Copilot (personal project).
- `experiments/` — tracked side experiments (parallel LLM arcade prototypes); not part of the course pipeline.
- `scratch/` — gitignored throwaway.
- `es/` — Spanish mirror: `es/docs/` mostly mirrors the docs tree but uses translated filenames (e.g. `docs/prompt-caching.md` ↔ `es/docs/cache-de-prompts.md`), so find the existing counterpart before creating a file. A few docs have no Spanish version, and `es/labs/` is partial and stale; the English docs are the source of truth. Spanish filenames are allowed only inside `es/`.

## Conventions

- Artifacts in English (code, comments, docs, commits, file names); chat replies may follow the user's language.
- Docs are AI-first: tables/key-value lists over prose, one concept per file, a `README.md` index in every directory.
- Filenames: lowercase-with-hyphens. Commits: Conventional Commits in English, scoped by area (`docs(playbook):`, `chore(submodule):`).

## Submodule workflow

- `proyecto-personal/` is `Jrgil20/edge-clean-copilot`. The checkout is on `main`; check `git -C proyecto-personal branch --show-current`. Don't switch branches or move the pointer unless asked.
- `.agents/dev-ai-toolkit` is a second, tooling-only submodule.
- Commit and push inside `proyecto-personal/` first, then commit the updated pointer in this repo (`chore(submodule): ...`).
- `proyecto/` is a submodule (`Jrgil20/devsecops-local`); commit and push inside it first, then update the pointer here. `proyecto-hardwareguard/` is a paused submodule.
- No CI, lint or root build: verification is per subproject.

## Course project (`proyecto/`)

Chosen idea: Option 6 — DevSecOps Local, a 100 % local assistant for PR, architecture and error review on the DGX Spark. Foundational docs live in `proyecto/docs/` (Spanish): vision, scope, functional and non-functional requirements, features and suggested stack. HardwareGuard AI stays in `proyecto-hardwareguard/` as a reduced-scope PoC planned after the core deliverable (`proyecto/docs/09-roadmap-nucleo-poc-spark.md`); don't implement it before the core is on track. Don't reuse the Edge Clean Copilot commands, ports, measurements or claims here.

## Personal project (`proyecto-personal/`)

Fine-tuned SLM (Qwen2.5-Coder-1.5B-Instruct, LoRA) quantized to GGUF Q4_K_M, served by `llama.cpp`, wrapped by a hexagonal TypeScript CLI that refactors code toward Clean Architecture/DDD offline. Operating model: "Cold Staging, Hot Burst" — develop/test offline with mocks, then burst to the DGX Spark for training/evaluation.

Pipeline: `dataset/` (ChatML JSONL) → `training/` (recipes → LoRA → GGUF) → `models/` + `bin/` wrappers → `cli/` → `evaluation/` (CAS benchmark).

CLI (`proyecto-personal/cli`, pnpm only, TypeScript ESM):

```bash
cd proyecto-personal/cli
pnpm install
pnpm test                          # vitest (all)
pnpm exec vitest run tests/domain/entities/SourceFile.test.ts   # single file
pnpm exec vitest run -t "extracts code blocks"                  # single test by name
pnpm build                         # tsc -> dist/
pnpm dev refactor <file> --mock    # no model server needed
```

Python tests use stdlib `unittest`, not pytest; run them from `proyecto-personal/` (full commands in `proyecto-personal/CLAUDE.md`). Model weights (`*.gguf`, `*.safetensors`, `output/`) are gitignored; never commit them.

## Cluster and publishing safety

- The DGX Spark is shared: don't kill processes you didn't start. The personal project (ECC) uses 8085/8086 and its scripts never touch 8080/8084; the course lab uses its assigned ports (e.g. 8080 brain, 8090 tool model).
- `proyecto-personal/evaluation/spark_day.sh` and `run_comparison.sh` never open SSH (run `spark_day.sh` on the Spark). Preserve that guarantee, and don't kill processes you didn't start.
- SSH/SCP/RSYNC to the Spark hosts (`dgx-spark`, `dgx-spark-alt`, `dgx-tunnel`, `192.168.6.0/24`) is pre-approved.
- `proyecto-personal/MODEL_CARD.md` mirrors the public Hugging Face card. Ask before editing it or running `proyecto-personal/training/upload_to_hf.sh`.

## Documentation claims

- Quote measured, attributed numbers only, from `proyecto-personal/evaluation/reports/`. Latest measured: CAS 74.83 (fine-tune) vs 58.0 (base) on 30 cases; ~12 tok/s on CPU-only i5-10310U. Never reintroduce unmeasured metrics (TTFT was removed on purpose).
