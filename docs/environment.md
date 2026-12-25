# Environment Specifications

Hardware and execution environment details for the course.

---

## 1. Training Workstation: NVIDIA DGX Spark

- **Architecture:** NVIDIA Grace Blackwell (GB10)
- **Unified Memory:** 128 GB Unified Memory
- **Purpose:** LoRA training bursts (20–40 min), synthetic data generation with teacher model (Qwen-30B), and direct GGUF conversion.
- **Full Guide:** See the [NVIDIA DGX Spark Reference Guide](./dgx/README.md).

---

## 2. Target Inference Environment (Edge / Laptops)

- **Architecture:** Commercial x86_64 / ARM / iGPU CPU
- **RAM:** 8 GB – 16 GB
- **Goal:** 100% offline execution with no dedicated GPU dependencies, targeting 35–70 tokens/s throughput via `llama.cpp` or `Ollama`.

---

## 3. Fallback Burst Environment: Ephemeral Cloud GPU (Google Colab / Kaggle)

When the DGX Spark is unavailable, smaller models (1.5B–4B) run inside free-tier cloud notebooks:

- **Reference GPU:** NVIDIA T4 (15 GB VRAM, Turing `sm_75`, ~12.7 GB system RAM).
- **Precision rule:** Use `float16` on T4 (no native `bfloat16` tensor cores); auto-select `bfloat16` only when `torch.cuda.is_bf16_supported()` and compute capability ≥ 8.0 (L4/A100/Blackwell).
- **Memory rule:** 1.5B LoRA fits comfortably in FP16; 4B fine-tuning requires 4-bit QLoRA (NF4) + gradient checkpointing + `batch_size=1`.
- **Persistence:** Disk is ephemeral — store datasets, adapters, GGUF binaries, and evaluation runs on **Google Drive** (default) or **Hugging Face Hub** (optional, via notebook secrets). Never commit weights to Git.
- **Workflow entry point:** [`devsecops-local/notebooks/colab-workflow.ipynb`](https://github.com/Jrgil20/devsecops-local/blob/main/notebooks/colab-workflow.ipynb).

