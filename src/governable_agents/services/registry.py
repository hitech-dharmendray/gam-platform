from governable_agents.core.errors import NotFound
from governable_agents.domain.contracts import McpTool

class ToolRegistry:
    def __init__(self, tools: list[McpTool]):
        self._tools={(t.name,t.version):t for t in tools}

    def resolve(self, name: str, version: str) -> McpTool:
        tool=self._tools.get((name,version))
        if not tool:
            raise NotFound(f"Tool {name}:{version} is not registered")
        return tool
