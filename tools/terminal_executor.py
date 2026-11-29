import ast
import re
import subprocess
import config
from tools.base import ToolRegistry
from tools.file_ops import resolve_workspace_path

DANGEROUS_COMMAND_RULES = [
    (r"(?:^|[;&|]\s*)(?:del|erase|rmdir|rd|rm|unlink|shred)\b", "File/directory deletion command is blocked"),
    (r"(?:^|[;&|]\s*)(?:remove-item|ri|clear-content)\b", "PowerShell destructive deletion command is blocked"),
    (r"(?:^|[;&|]\s*)(?:format|diskpart|bcdedit|shutdown|restart-computer|stop-computer|mkfs(?:\.\w+)?|dd)\b", "System/disk destructive command is blocked"),
    (r"\breg\s+delete\b", "Windows Registry deletion is blocked"),
    (r"\b(?:icacls|takeown|chown|chmod\s+-R)\b", "System permission modification command is blocked"),
    (r"\b(?:os\.remove|os\.unlink|os\.rmdir|os\.removedirs|shutil\.rmtree)\b", "Inline Python file deletion is blocked"),
    (r"\b(?:cmd(?:\.exe)?\s+/[ck]|powershell(?:\.exe)?\s+(?:-c|-command))\s+.*?\b(?:del|erase|rmdir|rd|rm|remove-item|format|shutdown)\b", "Subshell destructive command is blocked"),
    (r"(?:^|\s|[\"'])\.\.(?:[\\/]|$|\s|[\"'])", "Parent directory traversal ('..') outside workspace is blocked"),
]

DESTRUCTIVE_PY_FUNCS = {
    ("os", "remove"),
    ("os", "unlink"),
    ("os", "rmdir"),
    ("os", "removedirs"),
    ("shutil", "rmtree"),
}
DESTRUCTIVE_METHOD_NAMES = {"unlink", "rmtree", "rmdir"}

def check_dangerous_command(command: str) -> str:
    """Return a block reason if the shell command matches a destructive rule, else empty string."""
    cmd = command.strip()
    for pattern, reason in DANGEROUS_COMMAND_RULES:
        if re.search(pattern, cmd, re.IGNORECASE):
            return reason
    return ""

def _find_script_deletion_calls(command: str) -> list:
    """Inspect referenced .py script(s) inside workspace via AST for file-deletion API calls."""
    findings = []
    py_matches = re.findall(r'([a-zA-Z0-9_./\\-]+\.py)\b', command)
    for raw_path in py_matches:
        try:
            script_path = resolve_workspace_path(raw_path)
            if not script_path.exists() or not script_path.is_file():
                continue
            tree = ast.parse(script_path.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Attribute):
                    if isinstance(func.value, ast.Name) and (func.value.id, func.attr) in DESTRUCTIVE_PY_FUNCS:
                        findings.append(f"{script_path.name}: {func.value.id}.{func.attr}()")
                    elif func.attr in DESTRUCTIVE_METHOD_NAMES:
                        findings.append(f"{script_path.name}: .{func.attr}()")
                elif isinstance(func, ast.Name) and func.id in ("rmtree",):
                    findings.append(f"{script_path.name}: {func.id}()")
    return sorted(set(findings))

def run_shell(command: str, timeout: int = 15) -> str:
    """Run a shell command inside workspace with dangerous-command guard and [y/N] confirmation."""
    # 1. Always block dangerous/destructive shell commands
    block_reason = check_dangerous_command(command)
    if block_reason:
        return f"[Security Guard]: Blocked command '{command}' ({block_reason})."

    # 2. Inspect target Python script for file-deletion calls via AST
    script_deletions = _find_script_deletion_calls(command)
    if script_deletions and not config.ALLOW_FILE_DELETE:
        return (
            f"[Security Guard]: Blocked executing script containing file-deletion calls: "
            f"{', '.join(script_deletions)} (ALLOW_FILE_DELETE=false)."
        )

    cmd_lower = command.lower()
    if "workspace/" in cmd_lower or "workspace\\" in cmd_lower:
        cwd = config.BASE_DIR
    else:
        cwd = config.WORKSPACE_DIR

    # 3. Interactive [y/N] confirmation when CONFIRM_SHELL=true
    if config.CONFIRM_SHELL:
        print(f"\n\033[93m⚠️  [Shell Guard] Agent requests to run a command:\033[0m")
        print(f"    CWD : {cwd}")
        print(f"    CMD : {command}")
        if script_deletions:
            print(f"    \033[91mWARNING: Script calls deletion APIs: {', '.join(script_deletions)}\033[0m")
        try:
            answer = input("    Allow execution? [y/N]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            answer = ""
        if answer not in ("y", "yes"):
            return f"[Cancelled by user]: Execution of '{command}' was denied."

    try:
        # Using encoding="utf-8", errors="replace" prevents cp874/Thai Windows decoding crashes
        res = subprocess.run(
            command,
            shell=True,
            cwd=str(cwd),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout
        )
        out = (res.stdout or "").strip()
        err = (res.stderr or "").strip()
        result = []
        if out:
            result.append(f"STDOUT:\n{out}")
        if err:
            result.append(f"STDERR:\n{err}")
        return "\n".join(result) if result else "(Command executed successfully with no output)"
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds."
    except Exception as e:
        return f"Error executing command: {e}"

def register_terminal_tools(registry: ToolRegistry):
    registry.register(
        "run_shell",
        "Execute a non-interactive shell command or python script in the workspace (protected by Security Guard).",
        run_shell,
        "command: str"
    )
