# 🧠 Ghost-Coder Training & Intelligence Lab

โฟลเดอร์นี้รวมเครื่องมือและชุดข้อมูลสำหรับทำ **Fine-Tuning (QLoRA)** เพื่อต่อยอด Ghost-Coder ให้เชี่ยวชาญด้านความปลอดภัยไซเบอร์มากยิ่งขึ้น

---

## 📂 ไฟล์ภายในโฟลเดอร์
- `sample_dataset.json`: ชุดข้อมูลตัวอย่างคู่ **โค้ดที่มีช่องโหว่ ↔ การวิเคราะห์ช่องโหว่ (CWE) และโค้ดที่แก้ไขแล้ว** ในรูปแบบ Alpaca
- `dataset_builder.py`: สคริปต์ Python สำหรับดูจำนวนหรือเพิ่มตัวอย่างชุดข้อมูลใหม่ลงใน `sample_dataset.json`
- `train_lora.py`: สคริปต์ QLoRA Fine-Tuning (4-bit ด้วย Unsloth / PEFT) รองรับการ์ดจอ **NVIDIA VRAM 8GB** (เช่น RTX 4060) หรือ **Google Colab (GPU T4 ฟรี)**
- `Modelfile.template`: แม่แบบ Ollama Modelfile สำหรับนำโมเดลที่เทรนแล้วไปใช้งานใน Ollama

---

## 🚀 วิธีรันการเทรน (ฟรี ไม่มีค่าใช้จ่าย)

### วิธีที่ 1: รันบนเครื่องของคุณเอง (GPU 8GB VRAM ขึ้นไป)
1. สร้าง Python Virtual Environment ใหม่ แล้วติดตั้งไลบรารีที่จำเป็น:
   ```bash
   pip install unsloth "torch<2.6.0" "transformers>=4.45.0" datasets trl
   ```
2. รันสคริปต์เทรน:
   ```bash
   python training/train_lora.py
   ```
   *(หลังเทรนเสร็จ ระบบจะบันทึก LoRA Adapter ไว้ในโฟลเดอร์ `ghost-coder-lora/`)*

### วิธีที่ 2: รันฟรีบน Google Colab (ไม่ต้องใช้การ์ดจอเครื่องตัวเอง)
1. เปิด [Google Colab](https://colab.research.google.com)
2. เปลี่ยน Runtime เป็น **GPU (T4 - ฟรี)**
3. อัปโหลดไฟล์ `sample_dataset.json` และ `train_lora.py` แล้วสั่งรันได้เลย
