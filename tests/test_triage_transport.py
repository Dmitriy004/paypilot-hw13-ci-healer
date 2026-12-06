import importlib.util
import json
from pathlib import Path

def test_json_mode_and_usage_survive_invalid_content(monkeypatch, tmp_path):
    spec=importlib.util.spec_from_file_location('transport',Path(__file__).parents[1]/'evals/agent/triage.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    monkeypatch.setenv('OPENAI_API_KEY','test-only')
    monkeypatch.delenv('OPENROUTER_API_KEY',raising=False)
    monkeypatch.delenv('ANTHROPIC_API_KEY',raising=False)
    monkeypatch.setenv('TRIAGE_MODEL','gpt-4.1-mini-2025-04-14')
    log=tmp_path/'usage.jsonl';monkeypatch.setenv('TRIAGE_USAGE_FILE',str(log))
    sent=[]
    class Response:
        def __enter__(self):return self
        def __exit__(self,*args):return False
        def read(self):return json.dumps({'id':'synthetic-response','model':'snapshot','created':1,'choices':[{'message':{'content':'not-json'}}],'usage':{'prompt_tokens':11,'completion_tokens':3}}).encode()
    def open_request(req,**kwargs):
        sent.append(json.loads(req.data));return Response()
    monkeypatch.setattr(mod._opener,'open',open_request)
    text,_=mod._ask('Return JSON','public synthetic context')
    assert sent[0].get('response_format') == {'type':'json_object'}
    assert text == 'not-json'
    entry=json.loads(log.read_text())
    assert entry['usage']['prompt_tokens']==11
    assert entry['response_id']=='synthetic-response'
    assert 'test-only' not in log.read_text()
    assert 'messages' not in entry
