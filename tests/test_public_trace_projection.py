import importlib.util
import json
import pytest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("projection", Path(__file__).parents[1] / "scripts/project_ci_artifact.py")

def _module():
    mod = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(mod)
    return mod


def test_projection_retains_tool_evidence_and_removes_nested_prompts(tmp_path):
    source = tmp_path / "reports"
    trace = source / "traces" / "stamp" / "CASE.json"
    trace.parent.mkdir(parents=True)
    raw = {"case_id": "CASE", "tool_calls": [{"name": "check_limits", "result": {"monthly_remaining_eur": 964666}}], "trace": {"request_id": "r1", "span_id": "root1", "attributes": {"gen_ai.prompt": "PRIVATE_SENTINEL"}, "children": [{"name": "llm.call", "attributes": {"gen_ai.prompt": "PRIVATE_SENTINEL", "gen_ai.usage.input_tokens": 9, "gen_ai.request.model": "snapshot"}, "children": []}]}}
    trace.write_text(json.dumps(raw), encoding="utf-8")
    aggregate = source / "run-a.json"
    aggregate.write_bytes(b'{"cases":[{"trace_file":"reports/traces/stamp/CASE.json"}]}\n')
    target = tmp_path / "public"
    _module().project(source, target)
    assert (target / "run-a.json").read_bytes() == aggregate.read_bytes()
    text = (target / "traces/stamp/CASE.json").read_text(encoding="utf-8")
    assert "PRIVATE_SENTINEL" not in text
    obj = json.loads(text)
    assert obj["tool_calls"][0]["result"]["monthly_remaining_eur"] == 964666
    assert obj["trace"]["children"][0]["attributes"]["gen_ai.usage.input_tokens"] == 9
    assert obj["trace"]["request_id"] == "r1"
    assert len(obj["evidence_projection"]["original_sha256"]) == 64
    assert "PRIVATE_SENTINEL" in trace.read_text(encoding="utf-8")


def test_projection_retains_complete_public_final_answer_beyond_excerpt(tmp_path):
    source = tmp_path / "reports"
    trace = source / "traces" / "stamp" / "CASE.json"
    trace.parent.mkdir(parents=True)
    answer = "Public final answer: " + "x" * 600
    tool_message = json.dumps({"role": "assistant", "content": "INTERMEDIATE", "tool_calls": [{"id": "call1"}]})
    final_message = json.dumps({"role": "assistant", "content": answer, "tool_calls": []})
    raw = {"case_id": "C03-TECHMART", "answers": [answer[:400]], "trace": {"attributes": {}, "children": [
        {"name": "llm.call", "attributes": {"gen_ai.prompt": "PRIVATE_SENTINEL", "gen_ai.completion": tool_message}, "children": []},
        {"name": "llm.call", "attributes": {"gen_ai.prompt": "PRIVATE_SENTINEL", "gen_ai.completion": final_message}, "children": []}]}}
    trace.write_text(json.dumps(raw), encoding="utf-8")
    (source / "run-a.json").write_text('{"cases":[]}', encoding="utf-8")
    target = tmp_path / "public"
    _module().project(source, target)
    text = (target / "traces/stamp/CASE.json").read_text(encoding="utf-8")
    obj = json.loads(text)
    assert obj["public_final_answer"] == answer
    assert "PRIVATE_SENTINEL" not in text
    assert "INTERMEDIATE" not in text
    assert obj["answers"] == [answer[:400]]


@pytest.mark.parametrize("case_id,text,tool_calls", [
    ("OTHER", "public answer", []),
    ("C03-TECHMART", "TX-9999 is eligible", []),
    ("C03-TECHMART", "sk-proj-" + "x" * 32, []),
    ("C03-TECHMART", "intermediate tool message", [{"id": "call1"}]),
])
def test_full_answer_guard_rejects_out_of_scope_content(case_id, text, tool_calls):
    payload = {"case_id": case_id, "trace": {"name": "llm.call", "attributes": {"gen_ai.completion": json.dumps({"role": "assistant", "content": text, "tool_calls": tool_calls})}, "children": []}}
    assert _module().approved_c03_answer(payload) is None


@pytest.mark.parametrize("location", ["aggregate_answer", "trace_answer", "tool_result"])
def test_public_projection_fails_closed_before_writing_secret_excerpt(tmp_path, location):
    source=tmp_path/'reports';source.mkdir()
    secret='sk-proj-'+'SYNTHETIC_SENTINEL_1234567890'
    aggregate={"cases":[{"id":"C03-TECHMART","answer":secret if location=='aggregate_answer' else 'public'}]}
    (source/'run-a.json').write_text(json.dumps(aggregate),encoding='utf-8')
    trace=source/'traces/stamp/C03.json';trace.parent.mkdir(parents=True)
    payload={"case_id":"C03-TECHMART","answers":[secret if location=='trace_answer' else 'public'],"tool_calls":[{"result":{"text":secret if location=='tool_result' else 'public'}}],"trace":{"attributes":{"gen_ai.prompt":"PRIVATE_SENTINEL"},"children":[]}}
    trace.write_text(json.dumps(payload),encoding='utf-8')
    destination=tmp_path/'public'
    with pytest.raises(ValueError,match='credential'):
        _module().project(source,destination)
    assert not destination.exists()
