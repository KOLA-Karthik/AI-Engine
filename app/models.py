from typing import Any, Dict, Optional, List
from pydantic import BaseModel

class NodeDef(BaseModel):
    name: str
    fn: str
    params: Optional[Dict[str, Any]] = None

class GraphSpec(BaseModel):
    nodes: List[NodeDef]
    edges: Dict[str, Any]
    start: str

class CreateGraphResp(BaseModel):
    graph_id: str

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}
    max_iterations: Optional[int] = 20

class RunResp(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    log: List[str]

class RunStateResp(BaseModel):
    run_id: str
    state: Dict[str, Any]
    log: List[str]
    finished: bool
