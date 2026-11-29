# 👻 Ghost-Coder

Autonomous AI Agent สำหรับงาน **Security Auditing, Vulnerability Research, Reverse Engineering, De-obfuscation และ Secure Coding**  
รันแบบ **Local 100% ฟรี ไม่มีค่า API** ผ่าน **Ollama** บนเครื่องของคุณเอง

---

## ✨ ความสามารถหลัก (Key Features)

- **Local & Uncensored LLM via Ollama**: เชื่อมต่อโมเดลรันในเครื่องผ่าน Ollama แนะนำโมเดล **14B แบบ Uncensored (`huihui_ai/qwen2.5-coder-abliterate:14b`)** สำหรับงาน Security Audit / Reverse Engineering เต็มรูปแบบ หรือรุ่นเบา `qwen2.5-coder:7b` ใช้เพียง Python Standard Library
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
  - โมเดล **14B Uncensored** (`huihui_ai/qwen2.5-coder-abliterate:14b` — แนะนำหลัก): ใช้ VRAM ~10–12 GB หรือการ์ดจอ 8 GB + RAM 16–32 GB (Ollama จะ offload ส่วนเกินไปใช้ RAM ให้อัตโนมัติ)
  - โมเดล **7B** (`qwen2.5-coder:7b` — ทางเลือกเครื่องสเปกกลาง): ใช้ VRAM ~5–6 GB หรือ RAM 16 GB+

---

## 🛠️ วิธีติดตั้ง (Installation)

### ขั้นตอนที่ 1: ติดตั้ง Ollama และโหลดโมเดล
1. ดาวน์โหลดและติดตั้ง Ollama จาก https://ollama.com/download
2. เปิด Terminal / PowerShell แล้วดาวน์โหลดโมเดลที่ต้องการ:

   **ตัวแนะนำหลัก — 14B Uncensored (เหมาะกับงาน Security / RE เต็มรูปแบบ ไม่ติดการปฏิเสธคำสั่ง):**
   ```bash
   ollama pull huihui_ai/qwen2.5-coder-abliterate:14b
   ```

   **ตัวทางเลือก — 7B (เบากว่า รันลื่นบนการ์ดจอ VRAM 6–8 GB):**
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

จากนั้นแก้ไขไฟล์ `.env` ให้ตรงกับโมเดลที่คุณดาวน์โหลดไว้ใน Ollama และตั้งค่าความปลอดภัย:
```env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=huihui_ai/qwen2.5-coder-abliterate:14b
TEMPERATURE=0.2

# ระบบป้องกันความปลอดภัย (แนะนำให้เปิดไว้)
CONFIRM_SHELL=true
ALLOW_FILE_DELETE=false
```
*(หากใช้รุ่น 7B ให้เปลี่ยน `DEFAULT_MODEL=qwen2.5-coder:7b` หรือถ้าไม่ได้ตั้งไว้ โปรแกรมจะเลือกโมเดลที่มีใน Ollama ให้อัตโนมัติ)*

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
| `/model <ชื่อโมเดล>` | สลับโมเดลที่ใช้งานอยู่ทันที เช่น `/model huihui_ai/qwen2.5-coder-abliterate:14b` หรือ `/model qwen2.5-coder:7b` |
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
  รัน `ollama pull huihui_ai/qwen2.5-coder-abliterate:14b` (หรือ `ollama pull qwen2.5-coder:7b`) เพื่อดาวน์โหลดโมเดลก่อนเริ่มใช้งาน
- **เครื่องตอบช้าหรือ RAM/VRAM ไม่พอ**:
  สลับจากรุ่น 14B ไปใช้รุ่นเบากว่า เช่น `qwen2.5-coder:7b` หรือ `qwen2.5-coder:3b` แล้วตั้งค่าใน `.env` หรือใช้คำสั่ง `/model`

---

## 🛡️ ระบบป้องกันความปลอดภัยในตัว (Built-in Security Guards)

Ghost-Coder มีระบบป้องกันหลายชั้นเปิดใช้งานไว้เป็นค่าเริ่มต้นเพื่อไม่ให้ AI ลบหรือแก้ไขไฟล์สำคัญในเครื่องของคุณ:

- **Workspace Path Jail**: จำกัดการอ่าน เขียน วิเคราะห์ และลบไฟล์ทั้งหมดให้อยู่ภายในโฟลเดอร์ `workspace/` เท่านั้น (บล็อก `../` และ path นอกโฟลเดอร์)
- **File Deletion Protection (`ALLOW_FILE_DELETE=false`)**: ปิดไม่ให้ AI ลบไฟล์ผ่าน `delete_file` / `clean_workspace` รวมถึงบล็อกการรันสคริปต์ Python ที่มีคำสั่งลบไฟล์ (`os.remove`, `shutil.rmtree`, `.unlink()`) โดยอัตโนมัติ *(หากต้องการเปิดใช้ให้ตั้ง `ALLOW_FILE_DELETE=true` ใน `.env` ซึ่งจะยังคงถามยืนยัน `[y/N]` ก่อนลบ)*
- **Shell Command Guard**: บล็อกคำสั่งลบไฟล์หรือคำสั่งทำลายระบบใน `run_shell` ทันที (`del`, `rm`, `rmdir`, `Remove-Item`, `format`, `shutdown`, `reg delete`, `..` ฯลฯ)
- **Interactive Confirmation (`CONFIRM_SHELL=true`)**: ถามยืนยัน `[y/N]` พร้อมแสดงคำสั่งเต็มทุกครั้งก่อนรัน `run_shell` *(สามารถตั้ง `CONFIRM_SHELL=false` ใน `.env` หากต้องการให้รันอัตโนมัติ)*

> **ข้อควรระวังเพิ่มเติม:** หากต้องการวิเคราะห์ไฟล์แปลกปลอมหรือมัลแวร์จริง แนะนำให้รัน Ghost-Coder ภายใน VM (VirtualBox/VMware), Windows Sandbox หรือ Docker และโปรเจกต์นี้พัฒนาขึ้นเพื่อการเรียนรู้และการตรวจสอบความปลอดภัยที่ได้รับอนุญาตเท่านั้น
