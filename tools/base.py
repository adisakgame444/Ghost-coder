from typing import Callable, Dict, Any, List
from dataclasses import dataclass

@dataclass
class Tool:
    name: str
    description: str
    func: Callable[..., Any]
    parameters_doc: str = ""

    def run(self, **kwargs) -> Any:
        try:
            return self.func(**kwargs)
        except Exception as e:
            return f"[Tool Error in {self.name}]: {str(e)}"

class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register(self, name: str, description: str, func: Callable[..., Any], parameters_doc: str = ""):
        self.tools[name] = Tool(name=name, description=description, func=func, parameters_doc=parameters_doc)

    def get(self, name: str) -> Tool:
        return self.tools.get(name)

    def list_all(self) -> List[Tool]:
        return list(self.tools.values())

    def format_tools_prompt(self) -> str:
        lines = []
        for t in self.tools.values():
            lines.append(f"- **{t.name}**: {t.description}")
            if t.parameters_doc:
                lines.append(f"  Params: {t.parameters_doc}")
        return "\n".join(lines)
