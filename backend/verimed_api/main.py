from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import init_db
from .routes import register_routes
from .services.agent_runtime import AgentRuntime


app = FastAPI(title="VeriMed API", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

runtime = register_routes(app, AgentRuntime())
init_db()


@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "model_provider": runtime.model_client.provider_status(), "features": len(runtime.tools.tools)}
