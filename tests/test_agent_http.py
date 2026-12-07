"""Runs the loop through the real anthropic client with the HTTP layer faked,
to check the actual request bodies (thinking blocks going back, caching, effort)."""

import json

import anthropic
import httpx2 as httpx  # the SDK moved to httpx2

from crashtriage.agent import AgentConfig, run_agent
from crashtriage.generator import make_batch


def message(content, stop):
    return {
        "id": "msg_x", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
        "content": content, "stop_reason": stop, "stop_sequence": None,
        "usage": {"input_tokens": 50, "output_tokens": 20, "cache_creation_input_tokens": 900,
                  "cache_read_input_tokens": 0},
    }


def test_real_client_request_bodies():
    replies = [
        message([{"type": "thinking", "thinking": "look first", "signature": "sig1"},
                 {"type": "tool_use", "id": "toolu_1", "name": "get_overview", "input": {}}], "tool_use"),
        message([{"type": "tool_use", "id": "toolu_2", "name": "define_group",
                  "input": {"name": "audio", "hypothesis": "h", "filter": {"thread": ["audio"]}}}], "tool_use"),
        message([{"type": "tool_use", "id": "toolu_3", "name": "finish",
                  "input": {"summaries": [{"name": "audio", "summary": "s"}]}}], "tool_use"),
    ]
    bodies = []

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json=replies[len(bodies) - 1])

    client = anthropic.Anthropic(api_key="test", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    reports, _ = make_batch(4, 150)
    result = run_agent(reports, client, AgentConfig(model="haiku", effort="low"))

    assert result.meta["stopped"] == "finished"
    first, second = bodies[0], bodies[1]
    assert first["model"] == "claude-haiku-5-5"
    assert first["cache_control"] == {"type": "ephemeral"}
    assert first["output_config"] == {"effort": "low"}
    assert {t["name"] for t in first["tools"]} >= {"get_overview", "define_group", "finish"}

    # the thinking block (with its signature) has to go back unchanged on the next request
    assistant = second["messages"][1]
    assert assistant["role"] == "assistant"
    assert assistant["content"][0] == {"type": "thinking", "thinking": "look first", "signature": "sig1"}
    tool_result = second["messages"][2]["content"][0]
    assert tool_result["type"] == "tool_result" and tool_result["tool_use_id"] == "toolu_1"
    assert json.loads(tool_result["content"])["reports"] == len(reports)

    assert result.meta["usage"]["cache_write_tokens"] == 2700
