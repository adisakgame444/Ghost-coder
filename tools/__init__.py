from .base import ToolRegistry
from .file_ops import register_file_tools
from .deobfuscator import register_deobfuscator_tools
from .binary_analyzer import register_binary_tools
from .terminal_executor import register_terminal_tools
from .vuln_scanner import register_vuln_scanner_tool
from .knowledge_tool import register_knowledge_tool

def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    register_file_tools(registry)
    register_deobfuscator_tools(registry)
    register_binary_tools(registry)
    register_terminal_tools(registry)
    register_vuln_scanner_tool(registry)
    register_knowledge_tool(registry)
    return registry

__all__ = ["ToolRegistry", "build_default_registry"]
