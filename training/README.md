# 🧠 Ghost-Coder Training & Intelligence Lab

This directory contains the tools and datasets to fine-tune and augment Ghost-Coder into an elite cybersecurity AI.

---

## 📂 Contents
- `sample_dataset.json`: High-quality pairs of Vulnerable Code <-> Deep Vulnerability Analysis (CWE) & Patched Code.
- `dataset_builder.py`: Python utility to view or add new vulnerability training pairs.
- `train_lora.py`: Complete QLoRA fine-tuning script optimized for your **NVIDIA RTX 4060 (8GB VRAM)** or **Google Colab (Free T4 GPU)**.
- `Modelfile.template`: Ollama Modelfile to package your fine-tuned model directly into Ollama!

---

## 🚀 How to Run Training (Zero Cost)

### Option A: On Your PC with RTX 4060
1. Create a clean Python virtualenv and install Unsloth:
   ```bash
   pip install unsloth "torch<2.6.0" "transformers>=4.45.0" datasets trl
   ```
2. Run the training script:
   ```bash
   python train_lora.py
   ```
   *(Training takes ~1-2 hours on your RTX 4060 and produces a custom LoRA adapter!)*

### Option B: Free on Google Colab (Zero local load)
1. Open Google Colab (https://colab.research.google.com).
2. Set Runtime to **GPU (T4 - Free)**.
3. Upload `sample_dataset.json` and `train_lora.py`, then run!
