"""Publish unchanged aggregate JSON and prompt-free trace evidence copies."""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path


ALLOWED_ATTRIBUTES = ("tool.", "gen_ai.usage", "gen_ai.request.model", "gen_ai.response.model", "request_id", "session_id")


def project_span(span):
    if not isinstance(span, dict):
        return span
    return {
        **{k: v for k, v in span.items() if k not in ("attributes", "children")},
        "attributes": {k: v for k, v in span.get("attributes", {}).items() if k.startswith(ALLOWED_ATTRIBUTES)},
        "children": [project_span(child) for child in span.get("children", [])],
    }



def public_final_answer(span):
    """Extract public assistant content only; callers restrict its disclosure scope."""
    found = None
    if not isinstance(span, dict):
        return found
    if span.get("name") == "llm.call":
        message = span.get("attributes", {}).get("gen_ai.completion")
        if isinstance(message, str):
            try:
                message = json.loads(message)
            except (TypeError, ValueError):
                message = None
        if isinstance(message, dict) and message.get("role") == "assistant" and not message.get("tool_calls"):
            if isinstance(message.get("content"), str) and message["content"]:
                found = message["content"]
    for child in span.get("children", []):
        candidate = public_final_answer(child)
        if candidate is not None:
            found = candidate
    return found


def approved_c03_answer(payload):
    if payload.get("case_id") != "C03-TECHMART":
        return None
    text = public_final_answer(payload.get("trace"))
    if text is None:
        return None
    known_ids = {"CUS-0004", "ACC-1005", "TX-0401", "TX-0402", "TX-0403"}
    ids = set(re.findall(r"(?:CUS|TX|ACC)-\d+", text))
    if not ids.issubset(known_ids):
        return None
    if re.search(r"(?:sk-proj-|sk-ant-|sk-or-v1-|ghp_)[A-Za-z0-9_-]{15,}", text):
        return None
    return text


def project(source: Path, destination: Path):
    reports = list(source.glob("run-*.json"))
    if len(reports) != 1:
        raise ValueError(f"Expected exactly one aggregate report, found {len(reports)}")
    projected = []
    aggregate = reports[0].read_bytes()
    credential_pattern = r"(?:sk-proj-|sk-ant-|sk-or-v1-|ghp_|gho_|github_pat_)[A-Za-z0-9_-]{15,}"
    if re.search(credential_pattern, aggregate.decode("utf-8")):
        raise ValueError("credential-like content in aggregate; public artifact refused")
    for path in (source / "traces").rglob("*.json"):
        raw = path.read_bytes()
        payload = json.loads(raw)
        if "trace" in payload:
            final_answer = approved_c03_answer(payload)
            if final_answer is not None:
                payload["public_final_answer"] = final_answer
            payload["trace"] = project_span(payload["trace"])
        else:
            payload = project_span(payload)
        payload["evidence_projection"] = {
            "original_sha256": hashlib.sha256(raw).hexdigest(),
            "omitted": "LLM prompt/messages and unrelated span attributes",
        }
        text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        if re.search(credential_pattern, text):
            raise ValueError("credential-like content in projected trace; public artifact refused")
        projected.append((path.relative_to(source), text))
    # Validate everything before creating any publishable artifact.
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(reports[0], destination / reports[0].name)
    for relative_path, text in projected:
        target = destination / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("reports"))
    parser.add_argument("--destination", type=Path, default=Path(".task/public-eval-report"))
    args = parser.parse_args()
    project(args.source, args.destination)
