import re
from typing import List, Dict, Any
from tools.base import ToolRegistry
from tools.file_ops import resolve_workspace_path

# Security audit rules for Static Application Security Testing (SAST)
VULN_RULES: List[Dict[str, Any]] = [
    {
        "id": "SEC-SQLI-001",
        "name": "Potential SQL Injection",
        "cwe": "CWE-89",
        "severity": "HIGH",
        "pattern": r"(?:execute|raw|select|update|delete|insert)\s*\(\s*f[\"'].*?\{.*?\}",
        "desc": "SQL statement formatted dynamically using f-string without parameterized values.",
        "fix": "Use parameterized queries (e.g. cursor.execute('SELECT * FROM tbl WHERE id = %s', (id,)))"
    },
    {
        "id": "SEC-RCE-001",
        "name": "Command Injection via shell=True",
        "cwe": "CWE-78",
        "severity": "CRITICAL",
        "pattern": r"subprocess\.(?:run|Popen|call|check_output)\s*\(.*?shell\s*=\s*True",
        "desc": "subprocess invoked with shell=True allows command chaining and shell execution.",
        "fix": "Set shell=False and pass command and arguments as a list of strings: ['cmd', 'arg1']."
    },
    {
        "id": "SEC-RCE-002",
        "name": "Arbitrary Code Execution via eval/exec",
        "cwe": "CWE-94",
        "severity": "CRITICAL",
        "pattern": r"\b(?:eval|exec)\s*\(",
        "desc": "Dynamic execution of untrusted input can lead to complete server compromise.",
        "fix": "Avoid eval() and exec(). Use ast.literal_eval() if parsing literal data structures."
    },
    {
        "id": "SEC-DESER-001",
        "name": "Insecure Deserialization via pickle",
        "cwe": "CWE-502",
        "severity": "CRITICAL",
        "pattern": r"pickle\.(?:loads?|Unpickler)\s*\(",
        "desc": "pickle deserialization allows arbitrary code execution during unpickling.",
        "fix": "Use secure data interchange formats such as JSON, Protobuf, or MsgPack."
    },
    {
        "id": "SEC-SECRET-001",
        "name": "Hardcoded Secret / API Token",
        "cwe": "CWE-798",
        "severity": "HIGH",
        "pattern": r"(?:api_key|secret|password|token|private_key|auth_token)\s*=\s*[\"'][a-zA-Z0-9_\-\.\~]{10,}[\"']",
        "desc": "Sensitive secret credential hardcoded directly in source code.",
        "fix": "Store secrets in environment variables (.env) or a secret manager."
    },
    {
        "id": "SEC-XSS-001",
        "name": "DOM-based XSS via innerHTML",
        "cwe": "CWE-79",
        "severity": "HIGH",
        "pattern": r"\.innerHTML\s*=\s*",
        "desc": "Assigning unescaped user data to innerHTML leads to Cross-site Scripting (XSS).",
        "fix": "Use textContent or a secure sanitization library such as DOMPurify."
    },
    {
        "id": "SEC-CRYPTO-001",
        "name": "Weak Hash Algorithm (MD5 / SHA-1)",
        "cwe": "CWE-327",
        "severity": "MEDIUM",
        "pattern": r"hashlib\.(?:md5|sha1)\s*\(",
        "desc": "MD5 and SHA-1 have known collision weaknesses and must not be used for security.",
        "fix": "Use SHA-256 / SHA-3 for hashing, or Argon2id / bcrypt for passwords."
    }
]

def scan_vulnerabilities(target_path_or_code: str) -> str:
    """Scan source code or file for security vulnerabilities, OWASP Top 10 flaws, and hardcoded secrets."""
    content = target_path_or_code
    filename = "Input Code Snippet"
    if "\n" not in target_path_or_code and len(target_path_or_code) < 260:
        try:
            p = resolve_workspace_path(target_path_or_code)
            if p.exists() and p.is_file():
                content = p.read_text(encoding="utf-8", errors="replace")
                filename = p.name
        except PermissionError as e:
            return f"[Security Guard]: {e}"
        except OSError:
            pass

    lines = content.splitlines()
    findings = []

    for rule in VULN_RULES:
        for idx, line in enumerate(lines):
            if re.search(rule["pattern"], line, re.IGNORECASE):
                findings.append({
                    "line": idx + 1,
                    "code": line.strip(),
                    "rule": rule
                })

    report = [
        f"═════════════════════════════════════════════════════════════════",
        f"       GHOST-CODER :: SECURITY VULNERABILITY AUDIT REPORT        ",
        f"═════════════════════════════════════════════════════════════════",
        f"Target       : {filename}",
        f"Total Lines  : {len(lines)}",
        f"Issues Found : {len(findings)}",
        f"─────────────────────────────────────────────────────────────────\n"
    ]

    if not findings:
        report.append("[✓] No critical signature patterns detected in this scan.")
        report.append("Tip: Ensure logical flaws and access control checks are also audited manually.")
        return "\n".join(report)

    for i, f in enumerate(findings, 1):
        r = f["rule"]
        sev_color = "🔴" if r["severity"] == "CRITICAL" else ("🟠" if r["severity"] == "HIGH" else "🟡")
        report.append(f"Finding #{i}: {sev_color} [{r['severity']}] {r['name']} ({r['cwe']})")
        report.append(f"  Line {f['line']} : {f['code']}")
        report.append(f"  Detail  : {r['desc']}")
        report.append(f"  Fix     : {r['fix']}\n")

    return "\n".join(report)

def register_vuln_scanner_tool(registry: ToolRegistry):
    registry.register(
        "scan_vulnerabilities",
        "Scan code or file for security vulnerabilities (SQLi, RCE, Secrets, Deserialization, XSS, Weak Crypto).",
        scan_vulnerabilities,
        "target_path_or_code: str"
    )
