CODE_REVIEW_GRAPH = {
    "nodes": [
        {"name": "extract", "fn": "extract_functions"},
        {"name": "complexity", "fn": "check_complexity"},
        {"name": "detect", "fn": "detect_issues"},
        {"name": "suggest", "fn": "suggest_improvements"},
        {"name": "done", "fn": "suggest_improvements"}
    ],
    "edges": {
        "extract": "complexity",
        "complexity": "detect",
        "detect": "suggest",
        "suggest": {
            "state.get('quality_score',0) >= state.get('threshold',80)": "done",
            "state.get('quality_score',0) < state.get('threshold',80)": "complexity"
        }
    },
    "start": "extract"
}
