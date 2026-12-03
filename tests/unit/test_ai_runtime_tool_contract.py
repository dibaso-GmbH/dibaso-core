"""H0 — AI runtime tool-calling contract.

Asserts:
- A request WITHOUT tools serialises to a byte-identical payload to the
  pre-tool-calling shape (back-compat for plain ai_step callers).
- A request WITH tools serialises ``tools``/``tool_choice``.
- A mocked ``tool_calls`` response parses into an ``AIToolCall`` list and a
  ``finish_reason``.
- A ``role='tool'`` message round-trips through the payload.
"""

from __future__ import annotations

import json

import httpx
import pytest
from dibaso_ai_runtime import AIChatMessage, AIChatRequest, AIToolSpec
from dibaso_ai_runtime.openai_compatible import OpenAICompatibleProvider


def _provider(handler):
    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(transport=transport, base_url="http://testserver")
    return OpenAICompatibleProvider(
        base_url="http://testserver", api_key="k", model_name="mock-model", client=client
    )


@pytest.mark.asyncio
async def test_request_without_tools_is_byte_identical_payload():
    captured: dict = {}

    def handler(req: httpx.Request) -> httpx.Response:
        captured["payload"] = json.loads(req.content.decode())
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "hi"}, "finish_reason": "stop"}
                ],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            },
        )

    provider = _provider(handler)
    req = AIChatRequest(
        provider_alias="vllm_remote",
        model_alias="m",
        messages=[AIChatMessage(role="user", content="hi")],
    )
    resp = await provider.chat(req)

    assert resp.content == "hi"
    assert resp.tool_calls is None
    # No tools => payload must NOT carry tools / tool_choice, and messages must
    # not leak the new optional fields (tool_call_id / name).
    payload = captured["payload"]
    assert "tools" not in payload
    assert "tool_choice" not in payload
    assert payload["messages"] == [{"role": "user", "content": "hi"}]


@pytest.mark.asyncio
async def test_request_with_tools_serialises_tools_and_choice():
    captured: dict = {}

    def handler(req: httpx.Request) -> httpx.Response:
        captured["payload"] = json.loads(req.content.decode())
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
                ],
                "usage": {},
            },
        )

    provider = _provider(handler)
    tool = AIToolSpec(
        name="echo",
        description="echo a value",
        input_schema={
            "type": "object",
            "properties": {"value": {"type": "string"}},
            "required": ["value"],
            "additionalProperties": False,
        },
        strict=True,
    )
    req = AIChatRequest(
        provider_alias="vllm_remote",
        model_alias="m",
        messages=[AIChatMessage(role="user", content="go")],
        tools=[tool],
        tool_choice={"name": "echo"},
    )
    await provider.chat(req)

    payload = captured["payload"]
    assert payload["tools"] == [
        {
            "type": "function",
            "function": {
                "name": "echo",
                "description": "echo a value",
                "parameters": {
                    "type": "object",
                    "properties": {"value": {"type": "string"}},
                    "required": ["value"],
                    "additionalProperties": False,
                },
                "strict": True,
            },
        }
    ]
    assert payload["tool_choice"] == {"type": "function", "function": {"name": "echo"}}


@pytest.mark.asyncio
async def test_tool_calls_response_parses():
    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call_1",
                                    "type": "function",
                                    "function": {"name": "echo", "arguments": '{"value": "x"}'},
                                }
                            ],
                        },
                        "finish_reason": "tool_calls",
                    }
                ],
                "usage": {},
            },
        )

    provider = _provider(handler)
    req = AIChatRequest(
        provider_alias="vllm_remote",
        model_alias="m",
        messages=[AIChatMessage(role="user", content="go")],
    )
    resp = await provider.chat(req)

    assert resp.content == ""
    assert resp.finish_reason == "tool_calls"
    assert resp.tool_calls is not None
    assert len(resp.tool_calls) == 1
    call = resp.tool_calls[0]
    assert call.id == "call_1"
    assert call.name == "echo"
    assert json.loads(call.arguments_json) == {"value": "x"}


@pytest.mark.asyncio
async def test_tool_role_message_round_trips():
    captured: dict = {}

    def handler(req: httpx.Request) -> httpx.Response:
        captured["payload"] = json.loads(req.content.decode())
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "final"}, "finish_reason": "stop"}
                ],
                "usage": {},
            },
        )

    provider = _provider(handler)
    req = AIChatRequest(
        provider_alias="vllm_remote",
        model_alias="m",
        messages=[
            AIChatMessage(role="user", content="go"),
            AIChatMessage(role="assistant", content=""),
            AIChatMessage(
                role="tool", content='{"echoed": "x"}', tool_call_id="call_1", name="echo"
            ),
        ],
    )
    resp = await provider.chat(req)

    assert resp.content == "final"
    tool_msg = captured["payload"]["messages"][-1]
    assert tool_msg["role"] == "tool"
    assert tool_msg["tool_call_id"] == "call_1"
    assert tool_msg["name"] == "echo"
    assert tool_msg["content"] == '{"echoed": "x"}'
