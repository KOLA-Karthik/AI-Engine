from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from .models import GraphSpec, CreateGraphResp, RunRequest, RunResp, RunStateResp
from .engine import Engine
from .workflows import CODE_REVIEW_GRAPH
import uvicorn
import os

app = FastAPI()
engine = Engine()

@app.on_event("startup")
async def startup():
    # create example graph and print id
    example_id = engine.create_graph(CODE_REVIEW_GRAPH)
    print("Graph ID:", example_id)

@app.get("/")
async def root():
    # friendly root endpoint showing status and available example graphs
    return {
        "status": "ok",
        "message": "Mini Workflow Engine running. Use /docs for API docs.",
        "example_graphs": list(engine.graphs.keys())
    }

@app.get("/favicon.ico")
async def favicon():
    # serve favicon if present
    path = os.path.join(os.path.dirname(__file__), "static", "favicon.ico")
    if os.path.exists(path):
        return FileResponse(path, media_type="image/x-icon")
    raise HTTPException(status_code=404, detail="favicon not found")

@app.post("/graph/create", response_model=CreateGraphResp)
async def create_graph(spec: GraphSpec):
    gid = engine.create_graph(spec.dict())
    return CreateGraphResp(graph_id=gid)

@app.post("/graph/run", response_model=RunResp)
async def run_graph(req: RunRequest):
    rec = await engine.run_graph(req.graph_id, req.initial_state or {}, req.max_iterations or 20)
    return RunResp(run_id=rec.run_id, final_state=rec.state, log=rec.log)

@app.get("/graph/state/{run_id}", response_model=RunStateResp)
async def get_state(run_id: str):
    rec = await engine.get_run(run_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunStateResp(run_id=rec.run_id, state=rec.state, log=rec.log, finished=rec.finished)

if __name__=="__main__":
    uvicorn.run("app.main:app",host="0.0.0.0",port=8000,reload=True)
