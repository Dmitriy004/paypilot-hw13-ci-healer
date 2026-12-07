import json
import os
import shutil
import subprocess
from pathlib import Path


def _bootstrap(tmp_path, outside=False, candidate=True, gate="daily", release_dirty=False):
    kit=tmp_path/'kit'
    scripts=kit/'scripts';scripts.mkdir(parents=True)
    original=Path(__file__).parents[1]/'scripts/ci_bootstrap_stand.sh'
    script=scripts/original.name;shutil.copyfile(original,script)
    source=kit/'stand_candidate/app/agent/tools.py'
    if candidate:
        source.parent.mkdir(parents=True);source.write_text('CANDIDATE_SENTINEL = True\n')
    stand=tmp_path/'other/stand' if outside else kit/'.task/l14-dependencies/stand'
    l11=tmp_path/'l11'
    (stand/'.git').mkdir(parents=True);(l11/'.git').mkdir(parents=True)
    (stand/'app/agent').mkdir(parents=True)
    (stand/'app/agent/tools.py').write_text('DIRTY_SENTINEL = True\n' if release_dirty else 'ORIGINAL_SENTINEL = True\n')
    for folder in ('manual','generated'):
        path=l11/'tests'/folder/('test_fx_'+folder+'.py');path.parent.mkdir(parents=True);path.write_text('')
    commands=tmp_path/'bin';commands.mkdir()
    git=commands/'git';git.write_text('#!/bin/sh\nif [ "$3" = diff ]; then [ "$(cat "$2/app/agent/tools.py")" = "ORIGINAL_SENTINEL = True" ]; exit $?; fi\ncase "$2" in */stand) echo 74f1995ca8e8e64e4526e374535c2c4e71a2bde1;; *) echo c933eaecab798152ba1c2e032fd5e8cc8094ffbc;; esac\n');git.chmod(0o755)
    curl=commands/'curl';curl.write_text('#!/bin/sh\nexit 0\n');curl.chmod(0o755)
    docker=commands/'docker';docker.write_text('#!/usr/bin/env python\nimport os,json,pathlib\npathlib.Path(os.environ["CAPTURE"]).write_text(json.dumps({"has_expected_secret":os.environ.get("OPENAI_API_KEY")=="SYNTHETIC_ISOLATION_SENTINEL","provider":os.environ.get("LLM_PROVIDER"),"model":os.environ.get("LLM_MODEL")}))\n');docker.chmod(0o755)
    capture=tmp_path/'captured.json'
    env={**os.environ,'PATH':str(commands)+os.pathsep+os.environ['PATH'],'STAND_DIR':str(stand),'L11_DIR':str(l11),'GATE':gate,'L14_APPLY_SYSTEM_FIX':'0','OPENAI_API_KEY':'SYNTHETIC_ISOLATION_SENTINEL','CAPTURE':str(capture)}
    result=subprocess.run(['bash',str(script),'--start'],env=env,capture_output=True,text=True)
    return result,stand,capture


def test_bootstrap_supplies_stand_secret_without_writing_it_under_eval_mount(tmp_path):
    result,stand,capture=_bootstrap(tmp_path)
    assert result.returncode==0,result.stderr
    assert not (stand/'.env').exists()
    assert json.loads(capture.read_text()) == {'has_expected_secret':True,'provider':'openai','model':'gpt-5-mini-2025-08-07'}


def test_daily_build_uses_versioned_candidate_without_fix_flag(tmp_path):
    result,stand,_=_bootstrap(tmp_path)
    assert result.returncode==0,result.stderr
    assert (stand/'app/agent/tools.py').read_text()=='CANDIDATE_SENTINEL = True\n'


def test_daily_candidate_refuses_non_disposable_checkout_before_write(tmp_path):
    result,stand,capture=_bootstrap(tmp_path,outside=True)
    assert result.returncode==2
    assert (stand/'app/agent/tools.py').read_text()=='ORIGINAL_SENTINEL = True\n'
    assert not capture.exists()


def test_daily_candidate_missing_fails_closed_before_model_start(tmp_path):
    result,stand,capture=_bootstrap(tmp_path,candidate=False)
    assert result.returncode!=0
    assert not capture.exists()


def test_release_refuses_modified_daily_checkout_before_model_start(tmp_path):
    result,stand,capture=_bootstrap(tmp_path,outside=True,gate='release',release_dirty=True)
    assert result.returncode==2
    assert not capture.exists()
    assert (stand/'app/agent/tools.py').read_text()=='DIRTY_SENTINEL = True\n'


def test_release_clean_pinned_checkout_does_not_load_daily_candidate(tmp_path):
    result,stand,capture=_bootstrap(tmp_path,outside=True,gate='release')
    assert result.returncode==0,result.stderr
    assert capture.exists()
    assert (stand/'app/agent/tools.py').read_text()=='ORIGINAL_SENTINEL = True\n'
