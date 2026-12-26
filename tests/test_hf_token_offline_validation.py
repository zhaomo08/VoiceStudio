"""显式保存/验证令牌可联网，但不能解除模型下载的离线保护。"""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


_ROOT = Path(__file__).resolve().parents[1]
_TOKEN = "hf_syntheticofflinevalidation0123456789"
_SCRIPT = r'''
import json, os, sys
import httpx
import huggingface_hub
from huggingface_hub import constants

seen = []
status = int(sys.argv[2])
token = os.environ["HF_TOKEN"]
original_client = httpx.Client

def handler(request):
    seen.append({"url": str(request.url), "auth": request.headers.get("authorization")})
    assert str(request.url) == "https://huggingface.co/api/whoami-v2"
    assert request.headers["authorization"] == "Bearer " + token
    return httpx.Response(status, headers={"Location": "https://untrusted.example/account"}, json={
        "name": "alice", "auth": {"accessToken": {"displayName": "synthetic", "role": "read"}},
    })

class MockClient(original_client):
    def __init__(self, *args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        super().__init__(*args, **kwargs)

httpx.Client = MockClient
sys.path.insert(0, sys.argv[1])
from core import db
db.init_db()
from services import token_resolver

assert token_resolver.resolve() is None
assert seen == [], "background resolution must stay offline"
token_resolver.save_app_token(token)
token_resolver.invalidate_cache()
state = token_resolver.state(validate=True)
assert state["active"] == ("app" if status == 200 else None), state
assert seen, "explicit token check must contact the canonical account endpoint"
before = len(seen)
token_resolver.state()
token_resolver.invalidate_cache()
assert token_resolver.resolve() is None
assert len(seen) == before, "ordinary reads and resolution must not go online"
assert constants.HF_HUB_OFFLINE is True
assert os.environ["HF_HUB_OFFLINE"] == "1"
try:
    huggingface_hub.hf_hub_download("synthetic/missing", "config.json")
except Exception:
    pass
else:
    raise AssertionError("missing weights must not download")
assert len(seen) == before
print(json.dumps({"active":state["active"], "requests":len(seen)}))
'''


@pytest.mark.parametrize("status", [200, 401, 302])
def test_explicit_token_actions_preserve_offline_downloads(tmp_path, status):
    env = {
        **os.environ,
        "HF_HUB_OFFLINE": "1",
        "HF_ENDPOINT": "https://hf-mirror.com",
        "HF_TOKEN": _TOKEN,
        "HF_HOME": str(tmp_path / "empty-hf"),
        "HF_HUB_CACHE": str(tmp_path / "empty-hf" / "hub"),
        "HF_TOKEN_PATH": str(tmp_path / "empty-hf" / "token"),
        "OMNIVOICE_DATA_DIR": str(tmp_path / "data"),
        "OMNIVOICE_DISABLE_FILE_LOG": "1",
    }
    result = subprocess.run(
        [sys.executable, "-c", _SCRIPT, str(_ROOT / "backend"), str(status)],
        cwd=_ROOT, env=env, capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stderr[-3000:]
    assert _TOKEN not in result.stdout
    assert json.loads(result.stdout.strip().splitlines()[-1])["active"] == (
        "app" if status == 200 else None
    )
