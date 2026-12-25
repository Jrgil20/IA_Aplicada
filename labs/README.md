# Labs — Applied AI

Directory for tracking, code, and deliverables for the course practical laboratory sessions.

## Deliverables Structure

| Laboratory | Topic / Title | Status | Link | Colab / No-Spark |
| :--- | :--- | :--- | :--- | :--- |
| **Lab 01** | Environment Setup & Local Inference | *Draft* | [View Lab 01](./lab-01.md) | [colab-lab1.ipynb](./lab1/colab-lab1.ipynb) (T4 · 3B Q4_K_M) |
| **Lab 02** | Interactive Multimodal VLM (Gemma 3 + Webcam) | *Ready* | [View Lab 02](./lab-02.md) | [colab-lab2.ipynb](./lab2/colab-lab2.ipynb) (T4 · Gemma 3 4B Q4 + mmproj) |
| **Lab 03** | Autonomous Code Agents & Data Auditing | *Completed* | [Report](./lab-03.md) · [Guide & Demo](./lab3/README.md) | [colab-lab3.ipynb](./lab3/colab-lab3.ipynb) (CPU + T4 optional) |
| **Lab 04** | Connecting Agents to Systems (ERP via MCP) | *Completed* | [Report](./lab-04.md) · [Dashboard](./lab4/salidas/6-erp.html) | [colab-lab4.ipynb](./lab4/colab-lab4.ipynb) (CPU only) |
| **Lab 05** | Question Answering over Documents (RAG) | *Completed* | [Report](./lab-05.md) · [Guide & Code](./lab5/README.md) | [colab-lab5.ipynb](./lab5/colab-lab5.ipynb) (CPU tests + T4 3B eval) |
| **Lab 06** | Training a Character with LoRA (Maestro Yiyo) | *Completed* | [Report](./lab-06.md) · [Deliverables & Configs](./lab6/) | [colab-lab6.ipynb](./lab6/colab-lab6.ipynb) (T4 · QLoRA 4-bit FP16) |
| **Lab 07** | Agents with Tools (MCP + OpenCode) | *Completed* | [Report](./lab-07.md) · [Notes & Deliverables](./lab7/README.md) | [colab-lab7.ipynb](./lab7/colab-lab7.ipynb) (CPU MCP + T4 3B function calling) |

## Working Conventions

- Each lab is organized in its respective subfolder or `.md` file with the execution log, results, and associated scripts.
- All Colab notebooks share `/content/drive/MyDrive/ia-aplicada-workshops` when `USE_GDRIVE=True`, so `llama-server` and downloaded GGUF models are cached once and reused across all seven workshops.
- **Note for Lab 02:** `ggml-org/gemma-3-4b-it-GGUF` follows the gated `google/gemma-3-4b-it` terms; store `HF_TOKEN` in *Colab Secrets* if Hugging Face requires auth.
- **Note for Lab 06:** Colab T4 (`sm_75`) lacks native BF16; use [`lab6/config/entrenar-colab-t4.yaml`](./lab6/config/entrenar-colab-t4.yaml) or `colab-lab6.ipynb` (`float16` + 4-bit QLoRA).

