"""登记 Mini 已下载模型；只创建软链接，不复制权重、不覆盖现有目录。"""
from pathlib import Path


def main():
    roots = [
        Path("/Volumes/zhao/.cache/huggingface/hub"),
        Path("/Volumes/Samsung/mac-models/huggingface/hub"),
    ]
    for root in roots:
        if not root.is_dir():
            raise SystemExit(f"Mini model share unavailable: {root}")
    cache = Path.home() / "Library/Caches/VoiceStudio-Pro/huggingface/hub"
    cache.mkdir(parents=True, exist_ok=True)
    for root in roots:
        for source in sorted(root.glob("models--*")):
            target = cache / source.name
            if target.exists() or target.is_symlink():
                continue
            target.symlink_to(source, target_is_directory=True)
            print(f"Linked {source.name}")
    print(f"Model index: {cache}")


if __name__ == "__main__":
    main()
