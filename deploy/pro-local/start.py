"""Pro 本机启动入口：共享权重不可读时停止，禁止回退下载。"""
from pathlib import Path
import os
import sys

home = Path.home()
repo = Path(__file__).resolve().parents[2]
cache = home / "Library/Caches/VoiceStudio-Pro/huggingface"
model = cache / "hub/models--k2-fsa--OmniVoice"
try:
    revision = (model / "refs/main").read_text().strip()
    with (model / "snapshots" / revision / "config.json").open("rb") as stream:
        stream.read(1)
except OSError as exc:
    print(f"Mini model share unavailable: {exc}. Mount the zhao and Samsung SMB shares in Finder.", file=sys.stderr)
    raise SystemExit(75) from exc

os.environ.update({
    "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
    "HF_HOME": str(cache),
    "HF_HUB_CACHE": str(cache / "hub"),
    "HF_TOKEN_PATH": str(cache / "token"),
    "HF_HUB_OFFLINE": "1",
    "TRANSFORMERS_OFFLINE": "1",
    "OMNIVOICE_DATA_DIR": str(home / "Library/Application Support/VoiceStudio-Pro"),
    "OMNIVOICE_TTS_BACKEND": "omnivoice",
    "OMNIVOICE_ASR_BACKEND": "mlx-whisper",
    "OMNIVOICE_DEVICE": "mps",
    "OMNIVOICE_ANALYTICS_DISABLED": "1",
    "PYTHONPATH": str(repo / "backend"),
    "NO_PROXY": "localhost,127.0.0.1,::1",
    "no_proxy": "localhost,127.0.0.1,::1",
})
os.chdir(repo)
sys.path.insert(0, str(repo / "backend"))

# 先在主线程完成导入，避免和后台启动探测并发导入。
import transformers  # noqa: E402,F401
import uvicorn  # noqa: E402

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=3900)
