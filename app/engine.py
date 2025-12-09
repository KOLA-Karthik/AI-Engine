import asyncio, uuid, inspect
from typing import Dict, Any
from pydantic import BaseModel
from .tools import get_tool

class Graph:
    def __init__(self, graph_id: str, spec: Dict[str, Any]):
        self.graph_id = graph_id
        self.spec = spec
        self.node_map = {n['name']: n for n in spec.get("nodes", [])}
        self.edges = spec.get("edges", {})
        self.start = spec.get("start")

class RunRecord(BaseModel):
    run_id: str
    graph_id: str
    state: Dict[str, Any]
    log: list
    finished: bool = False

class Engine:
    def __init__(self):
        self.graphs = {}
        self.runs = {}
        self._lock = asyncio.Lock()

    def create_graph(self, spec):
        gid = str(uuid.uuid4())
        self.graphs[gid] = Graph(gid, spec)
        return gid

    async def run_graph(self, gid, initial_state, max_iterations=20):
        rid = str(uuid.uuid4())
        rec = RunRecord(run_id=rid, graph_id=gid, state=initial_state.copy(), log=[], finished=False)
        self.runs[rid] = rec
        g = self.graphs.get(gid)
        if not g:
            rec.finished=True
            return rec

        async with self._lock:
            current = g.start
            it = 0
            while current:
                it += 1
                nd = g.node_map.get(current)
                if not nd: break
                fn = get_tool(nd["fn"])
                params = nd.get("params") or {}
                if inspect.iscoroutinefunction(fn):
                    out = await fn(rec.state | params)
                else:
                    out = fn(rec.state | params)
                if isinstance(out, dict):
                    rec.state.update(out)
                nxt = g.edges.get(current)
                if isinstance(nxt,str):
                    current = nxt
                elif isinstance(nxt,dict):
                    chosen=None
                    for cond,tgt in nxt.items():
                        if eval(cond,{"__builtins__":{}},{"state":rec.state}):
                            chosen=tgt;break
                    current = chosen
                else:
                    current=None
                if it>=max_iterations: break
            rec.finished=True
        return rec

    async def get_run(self,rid):
        return self.runs.get(rid)
