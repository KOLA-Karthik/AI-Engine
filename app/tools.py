from typing import Dict, Any, Callable
import re

Tool = Callable[[dict], dict]
_TOOL_REGISTRY = {}

def register_tool(name: str):
    def decorator(fn: Tool):
        _TOOL_REGISTRY[name] = fn
        return fn
    return decorator

def get_tool(name: str) -> Tool:
    return _TOOL_REGISTRY[name]

@register_tool("extract_functions")
def extract_functions_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    code = state.get("code", "")
    funcs = []
    for line in code.splitlines():
        m = re.match(r"\s*def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", line)
        if m:
            funcs.append(m.group(1))
    state["functions"] = funcs
    return {"functions": funcs}

@register_tool("check_complexity")
def check_complexity_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    funcs = state.get("functions", [])
    code = state.get("code", "")
    lines = code.splitlines()
    complexities = {f: 1 + len(lines)//(len(funcs)+1) for f in funcs}
    state["complexities"] = complexities
    return {"complexities": complexities}

@register_tool("detect_issues")
def detect_issues_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    code = state.get("code", "")
    todos = [i+1 for i,l in enumerate(code.splitlines()) if "TODO" in l]
    long_lines = [i+1 for i,l in enumerate(code.splitlines()) if len(l)>120]
    issues = {"todos": todos, "long": long_lines, "count": len(todos)+len(long_lines)}
    state["issues"] = issues
    return {"issues": issues}

@register_tool("suggest_improvements")
def suggest_improvements_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    issues = state.get("issues", {})
    complexities = state.get("complexities", {})
    suggestions = []
    if issues.get("todos"): suggestions.append("Fix TODOs")
    if issues.get("long"): suggestions.append("Shorten long lines")
    for f,c in complexities.items():
        if c>5: suggestions.append(f"Refactor {f}")
    quality = max(0, 80 - issues.get("count",0)*5)
    state["quality_score"] = quality
    state["suggestions"] = suggestions
    return {"quality_score": quality, "suggestions": suggestions}
