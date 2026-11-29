import json
from pathlib import Path
from tools.base import ToolRegistry

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"

def query_security_knowledge(topic_or_cwe: str) -> str:
    """Query offline Security Knowledge Base for OWASP Top 10, CWE definitions, attack mechanics, and fixes."""
    topic = topic_or_cwe.lower().strip()
    results = []

    # 1. Search OWASP Top 10
    owasp_file = KNOWLEDGE_DIR / "owasp_top10.json"
    if owasp_file.exists():
        try:
            owasp_data = json.loads(owasp_file.read_text(encoding="utf-8"))
            for item in owasp_data:
                text_blob = f"{item['id']} {item['name']} {item['description']} {' '.join(item['patterns'])}".lower()
                if any(t in text_blob for t in topic.split()):
                    results.append(
                        f"📌 [OWASP {item['id']}: {item['name']}]\n"
                        f"Description: {item['description']}\n"
                        f"Common Patterns:\n" + "\n".join(f"  - {p}" for p in item['patterns']) + "\n"
                        f"Remediation: {item['remediation']}\n"
                    )
        except Exception:
            pass

    # 2. Search CWE Catalog
    cwe_file = KNOWLEDGE_DIR / "cwe_catalog.json"
    if cwe_file.exists():
        try:
            cwe_data = json.loads(cwe_file.read_text(encoding="utf-8"))
            for item in cwe_data:
                text_blob = f"{item['cwe_id']} {item['name']} {item['impact']}".lower()
                if any(t in text_blob for t in topic.split()):
                    results.append(
                        f"🔍 [{item['cwe_id']}: {item['name']}] (Severity: {item['severity']})\n"
                        f"Impact: {item['impact']}\n"
                        f"Vulnerable Example:\n  {item['vulnerable_example']}\n"
                        f"Secure Fix:\n  {item['secure_example']}\n"
                    )
        except Exception:
            pass

    if results:
        return "=== Security Knowledge Base Results ===\n\n" + "\n".join(results)
    return f"No direct match found for '{topic_or_cwe}'. Available topics: SQLi, RCE, OWASP, CWE-89, CWE-78, CWE-79, Deserialization, Access Control, Cryptography."

def register_knowledge_tool(registry: ToolRegistry):
    registry.register(
        "query_security_knowledge",
        "Search offline Security Knowledge Base for OWASP, CWE, and vulnerability remediation guidelines.",
        query_security_knowledge,
        "topic_or_cwe: str"
    )
