from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from .feature_catalog import FEATURE_SPECS, catalog_items
from .feature_schemas import EvaluationResponse, FeatureCatalogResponse, FeatureRequest
from .services.agent_runtime import AgentRuntime


def register_routes(app: FastAPI, runtime: AgentRuntime | None = None) -> AgentRuntime:
    runtime = runtime or AgentRuntime()
    app.get("/features", response_model=FeatureCatalogResponse)(lambda: FeatureCatalogResponse(items=catalog_items()))
    for spec in FEATURE_SPECS:
        for action in spec.actions:
            app.post(f"/{spec.feature}/{action}", response_model=EvaluationResponse)(_handler(runtime, spec.feature, action))
            app.post(f"/{spec.feature}/{action}/stream")(_stream_handler(runtime, spec.feature, action))
    return runtime


def _handler(runtime: AgentRuntime, feature: str, action: str):
    async def endpoint(payload: FeatureRequest) -> EvaluationResponse:
        return runtime.run(feature, action, payload)

    return endpoint


def _stream_handler(runtime: AgentRuntime, feature: str, action: str):
    async def endpoint(payload: FeatureRequest) -> StreamingResponse:
        result = runtime.run(feature, action, payload)

        async def iterator():
            for step in result.agent_trace:
                yield json.dumps({"type": "trace", "data": step.model_dump()}) + "\n"
            yield json.dumps({"type": "result", "data": result.model_dump()}) + "\n"

        return StreamingResponse(iterator(), media_type="application/x-ndjson")

    return endpoint