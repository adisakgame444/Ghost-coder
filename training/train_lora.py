"""
Ghost-Coder QLoRA Fine-Tuning Pipeline
Configured for NVIDIA RTX 4060 (8GB VRAM) or Google Colab (Free T4 GPU).
Uses Unsloth / PEFT for 4-bit high-efficiency training.
"""

# Install prerequisites before running:
# pip install unsloth "torch<2.6.0" "transformers>=4.45.0" datasets trl

import os
import json
from pathlib import Path

def train_ghost_coder():
    print("=" * 60)
    print("  GHOST-CODER :: QLoRA SECURITY FINE-TUNING PIPELINE")
    print("  Optimized for RTX 4060 8GB / Colab T4 GPU")
    print("=" * 60)

    try:
        from unsloth import FastLanguageModel
        import torch
        from datasets import Dataset
        from trl import SFTTrainer
        from transformers import TrainingArguments
    except ImportError:
        print("[!] Note: To run training, install Unsloth in a fresh environment:")
        print("    pip install unsloth")
        print("    (You can also run this script directly on Google Colab for free!)")
        return

    max_seq_length = 2048
    model_name = "Qwen/Qwen2.5-Coder-7B-Instruct"

    print(f"\n[1/4] Loading base model: {model_name} in 4-bit...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=max_seq_length,
        load_in_4bit=True,
    )

    print("\n[2/4] Setting up LoRA Adapters (Targeting attention and MLP layers)...")
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=16,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
    )

    print("\n[3/4] Loading training dataset...")
    data_path = Path(__file__).resolve().parent / "sample_dataset.json"
    with open(data_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    def formatting_prompts_func(examples):
        alpaca_prompt = """Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{}

### Input:
{}

### Response:
{}"""
        texts = []
        for inst, inp, out in zip(examples["instruction"], examples["input"], examples["output"]):
            texts.append(alpaca_prompt.format(inst, inp, out) + tokenizer.eos_token)
        return {"text": texts}

    dataset = Dataset.from_list(raw_data)
    dataset = dataset.map(formatting_prompts_func, batched=True)

    print("\n[4/4] Starting Training on RTX 4060 / Colab...")
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=max_seq_length,
        dataset_num_proc=2,
        packing=False,
        args=TrainingArguments(
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            warmup_steps=5,
            max_steps=60,
            learning_rate=2e-4,
            fp16=not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_bf16_supported(),
            logging_steps=1,
            optim="adamw_8bit",
            weight_decay=0.01,
            output_dir="outputs",
        ),
    )

    trainer.train()
    print("\n[✓] Training complete! Saving LoRA adapter to 'ghost-coder-lora'...")
    model.save_pretrained("ghost-coder-lora")
    tokenizer.save_pretrained("ghost-coder-lora")
    print("Done! You can now convert it to GGUF and run in Ollama.")

if __name__ == "__main__":
    train_ghost_coder()
