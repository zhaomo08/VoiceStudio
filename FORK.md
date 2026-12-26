# zhaomo08/VoiceStudio fork

自用学习/二开 fork，上游 [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio)。

## 本机运行（2026-11-29）

VoiceStudio 已迁移为 Pro 本机推理，Mini 仅通过 SMB 提供已下载模型。目录、启停、数据位置与更新步骤见 [Pro 运行说明](deploy/pro-local/README.md)。

本机凭据修复：`backend/services/hf_auth.py` 与 `token_resolver.py` 允许显式保存/测试 HF 令牌时访问官方账号接口，同时保持模型离线。回归用例在 `tests/test_hf_token_offline_validation.py`；今后 rebase 须保留此行为。

## 分支

| 分支 | 用途 | 规则 |
|---|---|---|
| `main` | 上游镜像 | 只快进到 `upstream/main`，绝不提交 |
| `develop` | 默认分支，自己开发 | 功能从这里切 `feat/*`；跟进上游用 `git rebase upstream/main` |
| `backup/pre-sync-20260929` | 旧 Tauri 时代的自定义提交 `e98efe44` | 只读备份 |

## 跟进上游

```bash
git fetch upstream
git switch main && git merge --ff-only upstream/main && git push origin main
git switch develop && git rebase upstream/main && git push --force-with-lease origin develop
```

上游一个月上千个提交，逐个 `cherry-pick` 跟不上（2026-10-24 一次落后 1330 个），改为整体 rebase。
develop 上的自有提交尽量少、尽量只碰独立文件，rebase 才不冲突。
`scripts/sync-upstream.sh` 是旧的 cherry-pick 流程留下的，只在想挑个别上游提交时用。

新文件优先放在独立路径（如本文件），少改上游已有文件，降低以后 cherry-pick 冲突。

## GitHub Actions

本 fork 已关闭 Actions（`gh api -X PUT repos/zhaomo08/VoiceStudio/actions/permissions -F enabled=false`）。
上游 workflow 写死了 `ghcr.io/debpalash/...` 并依赖上游 secrets，在 fork 上必然失败；每次同步 main 还会白跑全套 CI。
需要 CI 时再用 `-F enabled=true` 打开，并只启用需要的 workflow（`gh workflow disable/enable <name>`）。
