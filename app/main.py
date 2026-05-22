import os
from contextlib import asynccontextmanager

import httpx
import redis.asyncio as aioredis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.rag import RAGService

rag = RAGService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await rag.load()
    yield


app = FastAPI(title="rag-boilerplate", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str


@app.get("/health")
async def health():
    return {"status": "ok" if rag.ready else "loading"}


@app.get("/metadata")
async def metadata():
    return {
        "embedder": rag.embedder_name,
        "llm": rag.llm_model,
        "docs_count": rag.docs_count,
        "ready": rag.ready,
    }


@app.post("/ask")
async def ask(req: AskRequest):
    if not rag.ready:
        raise HTTPException(status_code=503, detail="model still loading")
    answer, sources = await rag.answer(req.question)
    return {"answer": answer, "sources": sources}


@app.get("/redis/ping")
async def redis_ping():
    redis_url = os.getenv("REDIS_URL", "redis://redis:6379")
    client = aioredis.from_url(redis_url)
    try:
        pong = await client.ping()
        return {"redis": "pong" if pong else "no response"}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Redis unreachable: {e}")
    finally:
        await client.aclose()


@app.get("/qdrant/collections")
async def qdrant_collections():
    qdrant_url = os.getenv("QDRANT_URL", "http://qdrant:6333")
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(f"{qdrant_url}/collections", timeout=5)
            r.raise_for_status()
            return r.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=502, detail=f"Qdrant unreachable: {e}")