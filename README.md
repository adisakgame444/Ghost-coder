# 👻 Ghost-Coder

Autonomous AI Agent สำหรับงาน **Security Auditing, Vulnerability Research, Reverse Engineering, De-obfuscation และ Secure Coding**  
รันแบบ **Local 100% ฟรี ไม่มีค่า API** ผ่าน **Ollama** บนเครื่องของคุณเอง

---

## ✨ ความสามารถหลัก (Key Features)

- **Local LLM via Ollama**: เชื่อมต่อโมเดลรันในเครื่องผ่าน Ollama (เช่น `qwen2.5-coder:7b` หรือโมเดลอื่นที่รองรับ) ใช้เพียง Python Standard Library
- **Autonomous ReAct Agent Loop**: คิด วางแผน เรียกใช้เครื่องมือ เขียนสคริปต์ ทดสอบรัน และแก้บั๊กเองอัตโนมัติ (Self-Healing) พร้อมระบบป้องกันการวนลูปและตรวจสอบผลการรัน (Verification Guard)
- **Static Vulnerability Scanner (SAST)**: สแกนโค้ดหาช่องโหว่ SQL Injection, Command Injection (`shell=True`), `eval`/`exec`, `pickle`, Hardcoded Secrets, DOM XSS และ Weak Hashing
- **Binary & PE/ELF Analyzer**: วิเคราะห์ไฟล์ `.exe`, `.dll`, Linux ELF, คำนวณ Shannon Entropy (ตรวจหาไฟล์แพ็ก/เข้ารหัส), ดึง ASCII Strings และคำนวณ MD5 / SHA-1 / SHA-256
- **De-obfuscation & AST Engine**: ถอดรหัส JavaScript (`\x..`, `\u....`, Base64) และวิเคราะห์โครงสร้าง Python AST
- **Offline Security Knowledge Base**: ฐานข้อมูล OWASP Top 10 และ CWE Catalog แบบออฟไลน์
- **QLoRA Fine-Tuning Pipeline**: มีสคริปต์และชุดข้อมูลตัวอย่างใน `training/` สำหรับต่อยอดเทรนโมเดลเฉพาะทาง

---

## 💻 ความต้องการของระบบ (Prerequisites)

- **OS**: Windows 10/11, macOS, หรือ Linux
- **Python**: เวอร์ชัน **3.9 ขึ้นไป** (แนะนำ 3.10+)
- **Git**: สำหรับโคลนโปรเจกต์
- **Ollama**: สำหรับรัน Local LLM ([ดาวน์โหลด Ollama](https://ollama.com/download))
- **RAM / VRAM แนะนำ**:
  - โมเดล `7b` (เช่น `qwen2.5-coder:7b`): ใช้ VRAM ~5–6 GB หรือ RAM 16 GB+
  - โมเดล `14b`: ใช้ VRAM ~10–12 GB หรือ RAM 24 GB+

---

## 🛠️ วิธีติดตั้ง (Installation)

### ขั้นตอนที่ 1: ติดตั้ง Ollama และโหลดโมเดล
1. ดาวน์โหลดและติดตั้ง Ollama จาก https://ollama.com/download
2. เปิด Terminal / PowerShell แล้วดาวน์โหลดโมเดลแนะนำ:
   ```bash
   ollama pull qwen2.5-coder:7b
   ```
3. ตรวจสอบว่า Ollama เซอร์วิสกำลังทำงานอยู่ (หากยังไม่เปิด ให้รัน):
   ```bash
   ollama serve
   ```

### ขั้นตอนที่ 2: โคลนโปรเจกต์
```bash
git clone https://github.com/adisakgame444/Ghost-coder.git
cd Ghost-coder
```

### ขั้นตอนที่ 3: สร้าง Virtual Environment และติดตั้ง Dependencies (แนะนำ)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> **หมายเหตุ:** ตัวแกนหลักของ Ghost-Coder ทำงานได้ด้วย Python Standard Library ล้วน (สามารถรัน `python main.py` ได้ทันทีแม้ไม่ได้ลงแพ็กเกจเสริม)

### ขั้นตอนที่ 4: ตั้งค่าไฟล์ `.env`
คัดลอกไฟล์ตัวอย่าง `.env.example` เป็น `.env`:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

จากนั้นแก้ไขไฟล์ `.env` ให้ตรงกับโมเดลที่คุณดาวน์โหลดไว้ใน Ollama:
```env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=qwen2.5-coder:7b
TEMPERATURE=0.2
```

---

## 🚀 วิธีใช้งาน (Usage)

เปิดโปรแกรมด้วยคำสั่ง:
```bash
python main.py
```

เมื่อเชื่อมต่อ Ollama สำเร็จ ระบบจะแสดงโมเดลที่พร้อมใช้งาน (หากไม่พบ `DEFAULT_MODEL` ระบบจะเลือกโมเดลแรกที่มีใน Ollama ให้อัตโนมัติ)

### คำสั่งพิเศษในโหมดแชต (CLI Commands)

| คำสั่ง | คำอธิบาย |
|---|---|
| `/help` | แสดงวิธีใช้และตัวอย่างคำสั่ง |
| `/models` | แสดงรายชื่อโมเดลทั้งหมดที่มีใน Ollama เครื่องนี้ |
| `/model <ชื่อโมเดล>` | สลับโมเดลที่ใช้งานอยู่ทันที เช่น `/model qwen2.5-coder:7b` |
| `/tools` | แสดงรายการเครื่องมือทั้งหมดที่ Agent เรียกใช้ได้ |
| `/clear` | ล้างประวัติการสนทนา (เริ่มบริบทใหม่) |
| `/exit` | ออกจากโปรแกรม |

### ตัวอย่างคำสั่งที่พิมพ์คุยกับ Ghost-Coder ได้
- `"ช่วยสแกนหาช่องโหว่ในไฟล์ workspace/app.py พร้อมเสนอโค้ดที่แก้ไขแล้ว"`
- `"วิเคราะห์ไฟล์ binary ชื่อ sample.exe ใน workspace ว่าถูก pack หรือไม่ และดึง strings ออกมาดู"`
- `"ช่วย deobfuscate โค้ด JavaScript ใน workspace/obfuscated.js"`
- `"อธิบายช่องโหว่ CWE-89 และแนวทางป้องกันตาม OWASP"`
- `"เขียนสคริปต์ Python ใน workspace/check_hash.py เพื่อคำนวณ SHA-256 แล้วสั่งรันทดสอบ"`

> **ข้อแนะนำการใช้งานไฟล์:** ให้นำไฟล์ที่ต้องการให้ Agent วิเคราะห์วางไว้ในโฟลเดอร์ `workspace/`

---

## 🧰 เครื่องมือที่ลงทะเบียนใน Agent (Built-in Tools)

| หมวดหมู่ | ชื่อ Tool | หน้าที่ |
|---|---|---|
| **File Ops** | `read_file`, `write_file`, `delete_file`, `clean_workspace`, `list_workspace` | อ่าน เขียน ลบ และจัดการไฟล์ใน `workspace/` |
| **Terminal** | `run_shell` | รันคำสั่ง shell / Python script (timeout 15 วินาที) |
| **Security Audit** | `scan_vulnerabilities` | สแกนช่องโหว่แบบ SAST (SQLi, RCE, Deserialization, Secrets, XSS, Weak Crypto) |
| **Knowledge Base** | `query_security_knowledge` | ค้นข้อมูล OWASP Top 10 และ CWE Catalog แบบออฟไลน์ |
| **De-obfuscator** | `deobfuscate_javascript`, `inspect_python_ast` | ถอดรหัส JS (hex/unicode/base64) และวิเคราะห์ Python AST |
| **Binary RE** | `analyze_binary`, `extract_strings`, `compute_hashes` | วิเคราะห์ PE/ELF header, entropy, strings และ hash |

---

## 📂 โครงสร้างโปรเจกต์ (Project Structure)

```text
Ghost-coder/
├── agent/                  # ReAct Agent loop, System Prompt, Verification Guards
├── knowledge/              # ฐานข้อมูลออฟไลน์ OWASP Top 10 & CWE Catalog (JSON)
├── providers/              # Ollama REST API client (pure Python)
├── tools/                  # เครื่องมือ RE, SAST, Deobfuscator, File Ops, Shell
├── training/               # ชุดข้อมูลและสคริปต์ QLoRA Fine-tuning (เสริม)
├── workspace/              # พื้นที่ทำงานสำหรับวาง/สร้างไฟล์ทดสอบ
├── .env.example            # ตัวอย่างไฟล์ตั้งค่า Environment
├── config.py               # ตัวโหลดค่าคอนฟิกและกำหนด WORKSPACE_DIR
├── main.py                 # โปรแกรมหลัก (Interactive Terminal CLI)
└── requirements.txt        # รายการ Python dependencies
```

---

## 🔧 การแก้ปัญหาเบื้องต้น (Troubleshooting)

- **ขึ้นเตือน `Ollama service is not running`**:
  ตรวจสอบว่าเปิดโปรแกรม Ollama หรือรัน `ollama serve` แล้ว และพอร์ต `11434` ไม่ถูกบล็อก
- **ขึ้นข้อความว่าไม่มีโมเดล (`Available models: None`)**:
  รัน `ollama pull qwen2.5-coder:7b` เพื่อดาวน์โหลดโมเดลก่อนเริ่มใช้งาน
- **เครื่องตอบช้าหรือ RAM/VRAM ไม่พอ**:
  สลับไปใช้โมเดลขนาดเล็กลง เช่น `qwen2.5-coder:3b` หรือ `qwen2.5-coder:1.5b` แล้วตั้งค่าใน `.env` หรือใช้คำสั่ง `/model`

---

## ⚠️ ข้อควรระวังด้านความปลอดภัย (Security Disclaimer)

- Tool `run_shell` สามารถรันคำสั่งบนเครื่องของคุณได้โดยตรง ควรใช้งานในสภาพแวดล้อมที่ควบคุมได้หรือโฟลเดอร์ทดลองเท่านั้น และตรวจสอบคำสั่งที่ Agent สร้างขึ้นเสมอ
- โปรเจกต์นี้พัฒนาขึ้นเพื่อการเรียนรู้ การตรวจสอบความปลอดภัย (Authorized Security Auditing) และการวิเคราะห์โค้ดเท่านั้น
