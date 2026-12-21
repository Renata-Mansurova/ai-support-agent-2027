import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.agent_candidate_2 import run_agent_candidate_2

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai_support_agent")

VERSION = "candidate_2"

app = FastAPI(
    title="AI Support Agent",
    version="1.0.0",
    description="AI assistant for online course customer support"
)


class PredictRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class PredictResponse(BaseModel):
    request_id: str
    version: str
    latency_ms: float
    result: dict


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/version")
def version():
    return {"version": VERSION}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    try:
        result = run_agent_candidate_2(payload.message)

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "request_id=%s version=%s latency_ms=%s status=success",
            request_id,
            VERSION,
            latency_ms
        )

        if hasattr(result, "model_dump"):
            result = result.model_dump()

        return {
            "request_id": request_id,
            "version": VERSION,
            "latency_ms": latency_ms,
            "result": result
        }

    except Exception:
        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "request_id=%s version=%s latency_ms=%s status=error",
            request_id,
            VERSION,
            latency_ms
        )

        return JSONResponse(
            status_code=503,
            content={
                "request_id": request_id,
                "version": VERSION,
                "error": "AI service temporarily unavailable",
                "latency_ms": latency_ms
            }
        )
