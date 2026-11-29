import re
import base64
import ast
from tools.base import ToolRegistry
from tools.file_ops import resolve_workspace_path

def deobfuscate_javascript(content_or_path: str) -> str:
    """De-obfuscate JavaScript strings (hex, unicode, base64) and format basic structure."""
    text = content_or_path
    if "\n" not in content_or_path and len(content_or_path) < 260:
        try:
            p = resolve_workspace_path(content_or_path)
            if p.exists() and p.is_file():
                text = p.read_text(encoding="utf-8", errors="replace")
        except PermissionError as e:
            return f"[Security Guard]: {e}"
        except OSError:
            pass

    # 1. Decode hex escapes: \x41 -> A
    def replace_hex(match):
        try:
            return chr(int(match.group(1), 16))
        except Exception:
            return match.group(0)

    decoded = re.sub(r'\\x([0-9a-fA-F]{2})', replace_hex, text)

    # 2. Decode unicode escapes: \u0041 -> A
    def replace_unicode(match):
        try:
            return chr(int(match.group(1), 16))
        except Exception:
            return match.group(0)

    decoded = re.sub(r'\\u([0-9a-fA-F]{4})', replace_unicode, decoded)

    # 3. Find embedded base64 strings and annotate them
    b64_matches = re.findall(r'["\']([A-Za-z0-9+/=]{16,})["\']', decoded)
    decoded_b64_notes = []
    for b in set(b64_matches[:10]):
        try:
            raw = base64.b64decode(b).decode("utf-8", errors="ignore")
            if any(c.isprintable() for c in raw):
                decoded_b64_notes.append(f"- Base64 '{b[:20]}...' -> '{raw[:80]}'")
        except Exception:
            pass

    summary = f"=== Deobfuscation Analysis ===\n"
    if decoded_b64_notes:
        summary += "Extracted Base64 Strings:\n" + "\n".join(decoded_b64_notes) + "\n\n"
    summary += "Processed Code Preview (first 2000 chars):\n"
    summary += decoded[:2000]
    return summary

def inspect_python_ast(code_or_path: str) -> str:
    """Inspect Python code AST to extract imports, function names, classes, and strings."""
    text = code_or_path
    if "\n" not in code_or_path and len(code_or_path) < 260:
        try:
            p = resolve_workspace_path(code_or_path)
            if p.exists() and p.is_file():
                text = p.read_text(encoding="utf-8", errors="replace")
        except PermissionError as e:
            return f"[Security Guard]: {e}"
        except OSError:
            pass

    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return f"SyntaxError while parsing AST: {e}"

    imports = []
    functions = []
    classes = []
    string_literals = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                imports.append(n.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for n in node.names:
                imports.append(f"{module}.{n.name}")
        elif isinstance(node, ast.FunctionDef):
            functions.append(node.name)
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if len(node.value) > 3:
                string_literals.append(node.value)

    res = [
        "=== Python AST Analysis ===",
        f"Imports: {', '.join(set(imports)) or 'None'}",
        f"Classes: {', '.join(classes) or 'None'}",
        f"Functions: {', '.join(functions) or 'None'}",
        f"Extracted Strings Count: {len(string_literals)}",
        "Sample Strings: " + str(string_literals[:10])
    ]
    return "\n".join(res)

def register_deobfuscator_tools(registry: ToolRegistry):
    registry.register(
        "deobfuscate_javascript",
        "Decode hex, unicode, and base64 strings in obfuscated JS.",
        deobfuscate_javascript,
        "content_or_path: str"
    )
    registry.register(
        "inspect_python_ast",
        "Extract imports, functions, classes, and hidden strings from Python code.",
        inspect_python_ast,
        "code_or_path: str"
    )
