import shutil
from pathlib import Path
import config
from tools.base import ToolRegistry

def resolve_workspace_path(path: str) -> Path:
    """Resolve a path strictly inside WORKSPACE_DIR (blocks path traversal and outside paths)."""
    workspace_root = config.WORKSPACE_DIR.resolve()
    p = Path(path)

    # Strip redundant leading 'workspace/' if relative
    if not p.is_absolute():
        parts = list(p.parts)
        if parts and parts[0].lower() == "workspace":
            parts = parts[1:]
            p = Path(*parts) if parts else Path(".")
        resolved = (workspace_root / p).resolve()
    else:
        resolved = p.resolve()

    if not resolved.is_relative_to(workspace_root):
        raise PermissionError(
            f"Access denied: '{path}' is outside the allowed workspace directory ({workspace_root})."
        )
    return resolved

_resolve_path = resolve_workspace_path

def _confirm_action(prompt_msg: str) -> bool:
    """Prompt user for explicit [y/N] confirmation."""
    try:
        answer = input(prompt_msg).strip().lower()
        return answer in ("y", "yes")
    except (EOFError, KeyboardInterrupt):
        return False

def read_file(path: str, max_lines: int = 400) -> str:
    """Read contents of a text file strictly inside workspace."""
    try:
        p = resolve_workspace_path(path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"

    if not p.exists():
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
    """Create or overwrite a file strictly inside workspace."""
    try:
        p = resolve_workspace_path(path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"

    if p == config.WORKSPACE_DIR.resolve() or p.name == ".gitkeep":
        return f"[Security Guard]: Cannot overwrite protected path '{path}'."

    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Successfully wrote {len(content)} characters to '{p.name}'"

def delete_file(path: str) -> str:
    """Delete a file inside workspace (blocked by default unless ALLOW_FILE_DELETE=true)."""
    if not config.ALLOW_FILE_DELETE:
        return "[Security Guard]: File deletion is disabled (ALLOW_FILE_DELETE=false). No files were deleted."

    try:
        p = resolve_workspace_path(path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"

    if p == config.WORKSPACE_DIR.resolve() or p.name == ".gitkeep":
        return f"[Security Guard]: Cannot delete protected path '{path}'."

    if not p.exists():
        return f"File '{path}' not found."

    if not _confirm_action(f"\033[93m⚠️  [Delete Guard] Allow deleting '{p}'? [y/N]: \033[0m"):
        return f"[Cancelled by user]: Deletion of '{p.name}' was denied."

    if p.is_file():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)
    return f"Successfully deleted: {p.name}"

def clean_workspace() -> str:
    """Clean all test files inside workspace while preserving .gitkeep (blocked unless ALLOW_FILE_DELETE=true)."""
    if not config.ALLOW_FILE_DELETE:
        return "[Security Guard]: Workspace cleanup is disabled (ALLOW_FILE_DELETE=false). No files were deleted."

    workspace_root = config.WORKSPACE_DIR.resolve()
    targets = [item for item in workspace_root.iterdir() if item.name != ".gitkeep"]
    if not targets:
        return "Workspace is already clean."

    if not _confirm_action(
        f"\033[93m⚠️  [Delete Guard] Allow deleting {len(targets)} item(s) inside workspace? [y/N]: \033[0m"
    ):
        return "[Cancelled by user]: Workspace cleanup was denied."

    count = 0
    for item in targets:
        if item.is_file():
            item.unlink()
            count += 1
        elif item.is_dir():
            shutil.rmtree(item)
            count += 1
    return f"Successfully cleaned workspace ({count} items removed)."

def list_workspace(directory: str = "") -> str:
    """List files in the workspace or a subdirectory inside workspace."""
    try:
        p = resolve_workspace_path(directory) if directory else config.WORKSPACE_DIR.resolve()
    except PermissionError as e:
        return f"[Security Guard]: {e}"

    if not p.exists():
        return f"Directory '{directory}' does not exist."
    items = []
    for item in p.iterdir():
        if item.name == ".gitkeep":
            continue
        kind = "DIR " if item.is_dir() else "FILE"
        items.append(f"[{kind}] {item.name}")
    return "\n".join(items) if items else "(Empty directory)"

def register_file_tools(registry: ToolRegistry):
    registry.register(
        "read_file",
        "Read file content with line numbers (restricted to workspace).",
        read_file,
        "path: str, max_lines: int (default 400)"
    )
    registry.register(
        "write_file",
        "Write or overwrite a file inside workspace.",
        write_file,
        "path: str, content: str"
    )
    registry.register(
        "delete_file",
        "Delete a specific file from workspace (requires ALLOW_FILE_DELETE=true and user confirmation).",
        delete_file,
        "path: str"
    )
    registry.register(
        "clean_workspace",
        "Clean files in workspace (requires ALLOW_FILE_DELETE=true and user confirmation).",
        clean_workspace,
        ""
    )
    registry.register(
        "list_workspace",
        "List files and folders inside workspace.",
        list_workspace,
        "directory: str (optional, default workspace root)"
    )
