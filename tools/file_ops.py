import os
import shutil
from pathlib import Path
from tools.base import ToolRegistry
from config import WORKSPACE_DIR

def _resolve_path(path: str) -> Path:
    p = Path(path)
    # Strip redundant leading 'workspace/' if present
    parts = list(p.parts)
    if parts and parts[0].lower() == "workspace":
        parts = parts[1:]
        p = Path(*parts) if parts else Path(".")
    if not p.is_absolute():
        p = WORKSPACE_DIR / p
    return p

def read_file(path: str, max_lines: int = 400) -> str:
    """Read contents of a text file."""
    p = _resolve_path(path)
    if not p.exists():
        alt = WORKSPACE_DIR / "workspace" / Path(path).name
        if alt.exists():
            p = alt
        else:
            return f"Error: File '{path}' does not exist."
    if p.is_dir():
        return f"Error: '{path}' is a directory, not a file."
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        truncated = lines[:max_lines]
        result = "\n".join(f"{i+1:4d} | {line}" for i, line in enumerate(truncated))
        if len(lines) > max_lines:
            result += f"\n... [Truncated: showing {max_lines} of {len(lines)} lines]"
        return result
    except Exception as e:
        return f"Error reading file: {e}"

def write_file(path: str, content: str) -> str:
    """Create or overwrite a file with given content."""
    p = _resolve_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

    # Mirror into WORKSPACE_DIR / workspace for compatibility
    try:
        mirror_dir = WORKSPACE_DIR / "workspace"
        mirror_dir.mkdir(parents=True, exist_ok=True)
        (mirror_dir / p.name).write_text(content, encoding="utf-8")
    except Exception:
        pass

    return f"Successfully wrote {len(content)} characters to '{p.name}'"

def delete_file(path: str) -> str:
    """Delete a file or clear test files from workspace."""
    p = _resolve_path(path)
    deleted = []
    if p.exists():
        if p.is_file():
            p.unlink()
            deleted.append(str(p.name))
        elif p.is_dir():
            shutil.rmtree(p)
            deleted.append(str(p.name))

    # Also clean mirror if present
    mirror = WORKSPACE_DIR / "workspace" / Path(path).name
    if mirror.exists() and mirror.is_file():
        mirror.unlink()
        deleted.append(f"mirror {mirror.name}")

    if deleted:
        return f"Successfully deleted: {', '.join(deleted)}"
    return f"File '{path}' not found."

def clean_workspace() -> str:
    """Clean all test files inside workspace directory."""
    count = 0
    for item in WORKSPACE_DIR.iterdir():
        if item.is_file():
            item.unlink()
            count += 1
        elif item.is_dir():
            shutil.rmtree(item)
            count += 1
    return f"Successfully cleaned workspace ({count} items removed)."

def list_workspace(directory: str = "") -> str:
    """List files in the workspace or specific directory."""
    p = _resolve_path(directory) if directory else WORKSPACE_DIR
    if not p.exists():
        return f"Directory '{p}' does not exist."
    items = []
    for item in p.iterdir():
        kind = "DIR " if item.is_dir() else "FILE"
        items.append(f"[{kind}] {item.name}")
    return "\n".join(items) if items else "(Empty directory)"

def register_file_tools(registry: ToolRegistry):
    registry.register(
        "read_file",
        "Read file content with line numbers.",
        read_file,
        "path: str, max_lines: int (default 400)"
    )
    registry.register(
        "write_file",
        "Write or overwrite a file.",
        write_file,
        "path: str, content: str"
    )
    registry.register(
        "delete_file",
        "Delete a specific file from workspace.",
        delete_file,
        "path: str"
    )
    registry.register(
        "clean_workspace",
        "Delete all test files and clean the workspace completely.",
        clean_workspace,
        ""
    )
    registry.register(
        "list_workspace",
        "List files and folders in workspace.",
        list_workspace,
        "directory: str (optional, default workspace root)"
    )
