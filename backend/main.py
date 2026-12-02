"""FastAPI backend for UMKM-RAG."""
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import rag  # noqa: E402

app = FastAPI(title="UMKM-RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_STATE = {"settings": None, "model": None}


def get_rag_state():
    if _STATE["settings"] is None:
        args = SimpleNamespace(embedding=None)
        settings = rag.config(args)
        _STATE["settings"] = settings
        _STATE["model"] = rag.embedder(settings)
    return _STATE["settings"], _STATE["model"]


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    k: int = Field(default=3, ge=1, le=10)
    mode: str = Field(default="hybrid")
    domain: str = Field(default="")
    generate: bool = Field(default=True)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "umkm-rag-backend"}


@app.post("/api/ask")
def ask_rag(req: AskRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Pertanyaan tidak boleh kosong.")

    settings, model = get_rag_state()
    args = SimpleNamespace(
        embedding=None,
        k=req.k,
        mode=req.mode,
        topic="",
        status_hukum="",
        domain=req.domain,
        instansi="",
        tahun="",
        min_score=None,
        generate=req.generate,
    )

    try:
        hits, timing = rag.retrieve(settings, model, question, args)
        sources = []
        for idx, hit in enumerate(hits, 1):
            payload = hit.get("payload", {})
            sources.append(
                {
                    "rank": idx,
                    "chunk_id": hit.get("chunk_id") or payload.get("chunk_id", ""),
                    "doc_id": payload.get("doc_id", ""),
                    "title": payload.get("doc_title") or payload.get("judul", ""),
                    "section": payload.get("section_path") or payload.get("pasal", ""),
                    "source_file": payload.get("source_file", ""),
                    "score": round(float(hit.get("score", 0.0)), 4),
                    "content": payload.get("content", ""),
                }
            )

        answer = ""
        if req.generate:
            gen_result = rag.generate(settings, question, hits)
            if gen_result.get("abstain_reason") == "no_citation" and gen_result.get("raw_answer"):
                answer = gen_result["raw_answer"]
            else:
                answer = gen_result.get("answer", "")

        return {
            "question": question,
            "mode": req.mode,
            "answer": answer,
            "sources": sources,
            "timing": timing,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
