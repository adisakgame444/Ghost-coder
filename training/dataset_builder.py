"""
Ghost-Coder Dataset Builder
Generates fine-tuning dataset in standard Alpaca format for training security models.
"""
import json
from pathlib import Path

TRAIN_DIR = Path(__file__).resolve().parent

def add_training_pair(instruction: str, vulnerable_code: str, analysis_and_fix: str):
    """Add a new training pair to sample_dataset.json."""
    dataset_file = TRAIN_DIR / "sample_dataset.json"
    data = []
    if dataset_file.exists():
        try:
            data = json.loads(dataset_file.read_text(encoding="utf-8"))
        except Exception:
            data = []

    data.append({
        "instruction": instruction,
        "input": vulnerable_code,
        "output": analysis_and_fix
    })

    dataset_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[✓] Added sample! Total training samples: {len(data)}")

if __name__ == "__main__":
    dataset_file = TRAIN_DIR / "sample_dataset.json"
    if dataset_file.exists():
        data = json.loads(dataset_file.read_text(encoding="utf-8"))
        print(f"Current Training Dataset has {len(data)} high-quality security samples ready for LoRA training.")
