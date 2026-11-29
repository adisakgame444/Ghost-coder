import subprocess
from tools.base import ToolRegistry
from config import BASE_DIR, WORKSPACE_DIR

def run_shell(command: str, timeout: int = 15) -> str:
    """Run a shell command inside the workspace or project directory."""
    try:
        cmd_lower = command.lower()
        if "workspace/" in cmd_lower or "workspace\\" in cmd_lower:
            cwd = BASE_DIR
        else:
            cwd = WORKSPACE_DIR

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
        "Execute a non-interactive shell command or python script in the workspace.",
        run_shell,
        "command: str"
    )
