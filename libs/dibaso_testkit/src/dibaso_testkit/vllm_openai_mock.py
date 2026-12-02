from __future__ import annotations

import asyncio
import hashlib
import json
from typing import Any, Callable

from dibaso_common.observability import log_call
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse


def _deterministic_vector(text: str, dim: int = 8) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    vals = []
    for i in range(dim):
        b = digest[i]
        vals.append(round((b / 255.0) * 2.0 - 1.0, 6))
    return vals


def create_vllm_openai_mock_app(
    *,
    chat_handler: Callable[[str], str] | None = None,
    embedding_dim: int = 8,
    required_api_key: str | None = "test-key",
    mode: str = "ok",
) -> FastAPI:
    app = FastAPI()

    def _check_auth(authorization: str | None) -> None:
        if required_api_key is None:
            return
        expected = f"Bearer {required_api_key}"
        if authorization != expected:
            raise HTTPException(status_code=401, detail="Invalid API key")

    @app.get("/v1/models")
    @log_call("models")
    async def models(authorization: str | None = Header(default=None)) -> dict[str, Any]:
        _check_auth(authorization)
        return {
            "object": "list",
            "data": [{"id": "mock-model", "object": "model", "owned_by": "dibaso-testkit"}],
        }

    @app.post("/v1/chat/completions")
    @log_call("chat_completions")
    async def chat_completions(
        body: dict[str, Any], authorization: str | None = Header(default=None)
    ):
        _check_auth(authorization)
        model = body.get("model", "mock-model")
        messages = body.get("messages", [])
        stream = bool(body.get("stream", False))
        local_mode = body.get("mock_mode", mode)
        if local_mode == "rate_limit_429":
            raise HTTPException(status_code=429, detail="Rate limited")
        if local_mode == "upstream_5xx":
            raise HTTPException(status_code=503, detail="Upstream unavailable")
        if local_mode == "malformed_json":
            return JSONResponse(content="not-json", media_type="application/json")
        if local_mode == "timeout":
            await asyncio.sleep(2.0)
        if local_mode == "tool_loop_forever":
            # Always request a tool call, never finalise — exercises the
            # agent_tool budget cut-off (WF_AGENT_TOOL_BUDGET_EXCEEDED).
            tools = body.get("tools") or []
            first = tools[0] if tools else {}
            fn = (first.get("function") or {}) if isinstance(first, dict) else {}
            tool_name = fn.get("name") or first.get("name", "echo")
            return {
                "id": "chatcmpl-mock-loop",
                "object": "chat.completion",
                "created": 1735689600,
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call_loop",
                                    "type": "function",
                                    "function": {
                                        "name": tool_name,
                                        "arguments": '{"value": "again"}',
                                    },
                                }
                            ],
                        },
                        "finish_reason": "tool_calls",
                    }
                ],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            }
        if local_mode == "tool_call":
            # Function-calling loop: on the first turn (no tool result yet) ask
            # the model to call the first advertised tool; once a tool-role
            # message has been fed back, return a final content turn.
            has_tool_result = any(m.get("role") == "tool" for m in messages)
            tools = body.get("tools") or []
            if not has_tool_result and tools:
                first = tools[0]
                fn = (first.get("function") or {}) if isinstance(first, dict) else {}
                tool_name = (
                    body.get("mock_force_tool_name") or fn.get("name") or first.get("name", "echo")
                )
                tool_args = body.get("mock_tool_arguments") or '{"value": "ping"}'
                return {
                    "id": "chatcmpl-mock-tool-0001",
                    "object": "chat.completion",
                    "created": 1735689600,
                    "model": model,
                    "choices": [
                        {
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "content": None,
                                "tool_calls": [
                                    {
                                        "id": "call_mock_0001",
                                        "type": "function",
                                        "function": {"name": tool_name, "arguments": tool_args},
                                    }
                                ],
                            },
                            "finish_reason": "tool_calls",
                        }
                    ],
                    "usage": {"prompt_tokens": 12, "completion_tokens": 6, "total_tokens": 18},
                }
            tool_result = ""
            for msg in reversed(messages):
                if msg.get("role") == "tool":
                    tool_result = msg.get("content", "") or ""
                    break
            final = body.get("mock_final_content") or f"done:{tool_result}"
            return {
                "id": "chatcmpl-mock-tool-0002",
                "object": "chat.completion",
                "created": 1735689600,
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": final},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 14, "completion_tokens": 7, "total_tokens": 21},
            }
        last_text = ""
        for msg in reversed(messages):
            content = msg.get("content", "")
            if isinstance(content, str):
                last_text = content
                break
        output = f"mock:{last_text}" if chat_handler is None else chat_handler(last_text)
        if stream:

            async def _stream():
                if local_mode == "slow_first_token":
                    await asyncio.sleep(0.5)
                yield (
                    "data: "
                    + json.dumps({"choices": [{"delta": {"content": output[:4]}}]})
                    + "\n\n"
                )
                if local_mode == "stream_abort":
                    raise RuntimeError("stream aborted")
                yield (
                    "data: "
                    + json.dumps({"choices": [{"delta": {"content": output[4:]}}]})
                    + "\n\n"
                )
                yield "data: [DONE]\n\n"

            return StreamingResponse(_stream(), media_type="text/event-stream")
        return {
            "id": "chatcmpl-mock-0001",
            "object": "chat.completion",
            "created": 1735689600,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": output},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        }

    @app.post("/v1/embeddings")
    @log_call("embeddings")
    async def embeddings(
        body: dict[str, Any], authorization: str | None = Header(default=None)
    ) -> dict[str, Any]:
        _check_auth(authorization)
        model = body.get("model", "mock-embedding-model")
        input_ = body.get("input", "")
        if isinstance(input_, list):
            inputs = [str(x) for x in input_]
        else:
            inputs = [str(input_)]
        data = [
            {
                "object": "embedding",
                "index": i,
                "embedding": _deterministic_vector(text, embedding_dim),
            }
            for i, text in enumerate(inputs)
        ]
        return {
            "object": "list",
            "model": model,
            "data": data,
            "usage": {
                "prompt_tokens": sum(len(t.split()) for t in inputs),
                "total_tokens": sum(len(t.split()) for t in inputs),
            },
        }

    return app
