"""Agent loop tests with a scripted fake client, so no API key or money needed."""

import json
from types import SimpleNamespace as NS

from crashtriage.agent import AgentConfig, run_agent
from crashtriage.generator import make_batch
from crashtriage.pricing import request_cost


def usage(inp=1000, out=200, read=0, write=0):
    return NS(input_tokens=inp, output_tokens=out, cache_read_input_tokens=read, cache_creation_input_tokens=write)


def tool(tool_name, i, /, **args):
    return NS(type="tool_use", id=f"t{i}", name=tool_name, input=args)


def reply(*blocks, stop="tool_use", u=None):
    return NS(content=list(blocks), stop_reason=stop, usage=u or usage())


class FakeClient:
    def __init__(self, script):
        self.script = list(script)
        self.requests = []
        self.messages = self

    def create(self, **kwargs):
        # copy, because the agent keeps appending to the same list
        self.requests.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.script.pop(0)


def test_happy_path():
    reports, _ = make_batch(2, 200)
    client = FakeClient([
        reply(tool("get_overview", 1)),
        reply(tool("define_group", 2, name="audio", hypothesis="h", filter={"thread": ["audio"]}),
              tool("define_group", 3, name="input", hypothesis="h", filter={"thread": ["input"]})),
        reply(NS(type="text", text="done"),
              tool("finish", 4, summaries=[{"name": "audio", "summary": "a"}, {"name": "input", "summary": "b"}])),
    ])
    result = run_agent(reports, client, AgentConfig(model="haiku"))
    assert result.meta["stopped"] == "finished"
    assert result.meta["turns"] == 3
    assert result.meta["tool_calls"] == {"get_overview": 1, "define_group": 2, "finish": 1}
    assert {g.name for g in result.groups} == {"audio", "input"}

    # both tool results from turn 2 go back together in one user message, with matching ids
    last = client.requests[2]["messages"][-1]
    assert last["role"] == "user" and [b["tool_use_id"] for b in last["content"]] == ["t2", "t3"]
    # caching and effort are on every request
    assert all(r["cache_control"] == {"type": "ephemeral"} for r in client.requests)
    assert all(r["output_config"] == {"effort": "medium"} for r in client.requests)
    assert client.requests[0]["model"] == "claude-haiku-5-5"


def test_tool_errors_go_back_to_the_model():
    reports, _ = make_batch(2, 100)
    client = FakeClient([
        reply(tool("define_group", 1, name="x", hypothesis="h", filter={"colour": "red"})),
        reply(tool("finish", 2, summaries=[])),
    ])
    run_agent(reports, client, AgentConfig())
    err = client.requests[1]["messages"][-1]["content"][0]
    assert err["is_error"] and "unknown keys" in err["content"]


def test_nudges_once_then_gives_up():
    reports, _ = make_batch(2, 100)
    client = FakeClient([reply(NS(type="text", text="hmm"), stop="end_turn")] * 2)
    result = run_agent(reports, client, AgentConfig())
    assert result.meta["stopped"] == "no_finish"
    assert len(client.requests) == 2


def test_cost_cap_stops_the_run():
    reports, _ = make_batch(2, 100)
    pricey = usage(inp=200_000, out=50_000)  # about $0.90 a turn on Sonnet
    client = FakeClient([reply(tool("get_overview", i), u=pricey) for i in range(10)])
    result = run_agent(reports, client, AgentConfig(model="sonnet", max_cost_usd=2.0))
    assert result.meta["stopped"] == "cost_cap"
    assert result.meta["turns"] == 3


def test_turn_limit():
    reports, _ = make_batch(2, 100)
    client = FakeClient([reply(tool("get_overview", i)) for i in range(5)])
    result = run_agent(reports, client, AgentConfig(max_turns=5))
    assert result.meta["stopped"] == "max_turns"


def test_transcript_written(tmp_path):
    reports, _ = make_batch(2, 100)
    client = FakeClient([reply(tool("get_overview", 1)), reply(tool("finish", 2, summaries=[]))])
    run_agent(reports, client, AgentConfig(), transcript=tmp_path / "t.jsonl")
    lines = [json.loads(x) for x in (tmp_path / "t.jsonl").read_text().splitlines()]
    assert [x["calls"][0]["tool"] for x in lines] == ["get_overview", "finish"]


def test_pricing():
    # Sonnet: 1M uncached in + 1M out = $2 + $10
    assert request_cost("claude-sonnet-5-5", usage(1_000_000, 1_000_000)) == 12.0
    # cache reads on Sonnet are 5% of input price
    assert abs(request_cost("claude-sonnet-5-5", usage(0, 0, read=1_000_000)) - 0.10) < 1e-9
    # Haiku jumps to the higher rate once the prompt is over 100k
    small = request_cost("claude-haiku-5-5", usage(100_000, 0))
    big = request_cost("claude-haiku-5-5", usage(100_001, 0))
    assert abs(small - 0.01) < 1e-9 and abs(big - 0.0500005) < 1e-9
