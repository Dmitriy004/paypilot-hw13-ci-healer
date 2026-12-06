import json
import os
import subprocess
from pathlib import Path

def test_bootstrap_supplies_stand_secret_without_writing_it_under_eval_mount(tmp_path):
    stand=tmp_path/'mounted/stand';l11=tmp_path/'l11'
    (stand/'.git').mkdir(parents=True);(l11/'.git').mkdir(parents=True)
    for folder in ('manual','generated'):
        f=l11/'tests'/folder/('test_fx_'+folder+'.py');f.parent.mkdir(parents=True);f.write_text('')
    commands=tmp_path/'bin';commands.mkdir()
    git=commands/'git';git.write_text('#!/bin/sh\ncase "$2" in */stand) echo 74f1995ca8e8e64e4526e374535c2c4e71a2bde1;; *) echo c933eaecab798152ba1c2e032fd5e8cc8094ffbc;; esac\n');git.chmod(0o755)
    curl=commands/'curl';curl.write_text('#!/bin/sh\nexit 0\n');curl.chmod(0o755)
    docker=commands/'docker';docker.write_text('#!/usr/bin/env python\nimport os,json,pathlib\npathlib.Path(os.environ["CAPTURE"]).write_text(json.dumps({"has_expected_secret":os.environ.get("OPENAI_API_KEY")=="SYNTHETIC_ISOLATION_SENTINEL","provider":os.environ.get("LLM_PROVIDER"),"model":os.environ.get("LLM_MODEL")}))\n');docker.chmod(0o755)
    capture=tmp_path/'captured.json'
    env={**os.environ,'PATH':str(commands)+os.pathsep+os.environ['PATH'],'STAND_DIR':str(stand),'L11_DIR':str(l11),'L14_APPLY_SYSTEM_FIX':'0','OPENAI_API_KEY':'SYNTHETIC_ISOLATION_SENTINEL','CAPTURE':str(capture)}
    script=Path(__file__).parents[1]/'scripts/ci_bootstrap_stand.sh'
    result=subprocess.run(['bash',str(script),'--start'],env=env,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert not (stand/'.env').exists(), 'secret must never be written under evaluator mounts'
    assert json.loads(capture.read_text()) == {'has_expected_secret':True,'provider':'openai','model':'gpt-5-mini-2025-08-07'}
