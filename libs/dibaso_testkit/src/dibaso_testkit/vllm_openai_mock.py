"""Offline OpenAI-compatible (vLLM) mock: chat, streaming, tool calls, embeddings and failure modes.

``mode``: ok, rate_limit_429, upstream_5xx, malformed_json, timeout, slow_first_token, stream_abort,
tool_call (call the first tool once, then answer ``done:<tool result>``), tool_loop_forever.
"""

import asyncio
import hashlib
import json
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse

_ERRORS = {"rate_limit_429": (429, "Rate limited"), "upstream_5xx": (503, "Upstream unavailable")}


def _completion(model: str, message: dict[str, Any], tokens: tuple[int, int]) -> dict[str, Any]:
    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "created": 1735689600,
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", **message},
                "finish_reason": "tool_calls" if "tool_calls" in message else "stop",
            }
        ],
        "usage": {
            "prompt_tokens": tokens[0],
            "completion_tokens": tokens[1],
            "total_tokens": sum(tokens),
        },
    }


def _tool_call(name: str, arguments: str) -> dict[str, Any]:
    call = {
        "id": "call_mock",
        "type": "function",
        "function": {"name": name, "arguments": arguments},
    }
    return {"content": None, "tool_calls": [call]}


def create_vllm_openai_mock_app(*, required_api_key: str = "test-key", mode: str = "ok") -> FastAPI:
    app = FastAPI()

    def check_auth(authorization: str | None) -> None:
        if authorization != f"Bearer {required_api_key}":
            raise HTTPException(status_code=401, detail="Invalid API key")

    @app.get("/v1/models")
    async def models(authorization: str | None = Header(default=None)) -> dict[str, Any]:
        check_auth(authorization)
        return {"object": "list", "data": [{"id": "mock-model", "object": "model"}]}

    @app.post("/v1/chat/completions")
    async def chat_completions(body: dict[str, Any], authorization: str | None = Header(None)):
        check_auth(authorization)
        model = body.get("model", "mock-model")
        messages = body.get("messages", [])
        tools = body.get("tools") or []
        tool_name = tools[0]["function"]["name"] if tools else "echo"
        tool_results = [m.get("content") or "" for m in messages if m.get("role") == "tool"]
        if mode in _ERRORS:
            raise HTTPException(*_ERRORS[mode])
        if mode == "malformed_json":
            return JSONResponse(content="not-json")
        if mode == "timeout":
            await asyncio.sleep(2.0)
        if mode == "tool_loop_forever":
            return _completion(model, _tool_call(tool_name, '{"value": "again"}'), (1, 1))
        if mode == "tool_call" and tools and not tool_results:
            return _completion(model, _tool_call(tool_name, '{"value": "ping"}'), (12, 6))
        if mode == "tool_call":
            done = f"done:{tool_results[-1] if tool_results else ''}"
            return _completion(model, {"content": done}, (14, 7))
        texts = (m.get("content", "") for m in reversed(messages))
        output = f"mock:{next((t for t in texts if isinstance(t, str)), '')}"
        if not body.get("stream"):
            return _completion(model, {"content": output}, (10, 5))

        async def stream():
            if mode == "slow_first_token":
                await asyncio.sleep(0.5)
            yield f"data: {json.dumps({'choices': [{'delta': {'content': output[:4]}}]})}\n\n"
            if mode == "stream_abort":
                raise RuntimeError("stream aborted")
            yield f"data: {json.dumps({'choices': [{'delta': {'content': output[4:]}}]})}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")

    @app.post("/v1/embeddings")
    async def embeddings(
        body: dict[str, Any], authorization: str | None = Header(None)
    ) -> dict[str, Any]:
        check_auth(authorization)
        raw = body.get("input", "")
        inputs = [str(x) for x in raw] if isinstance(raw, list) else [str(raw)]
        tokens = sum(len(t.split()) for t in inputs)
        return {
            "object": "list",
            "model": body.get("model", "mock-embedding-model"),
            "data": [
                {
                    "object": "embedding",
                    "index": i,
                    "embedding": [
                        round(b / 255 * 2 - 1, 6) for b in hashlib.sha256(t.encode()).digest()[:8]
                    ],
                }
                for i, t in enumerate(inputs)
            ],
            "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
        }

    return app
