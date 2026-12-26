# Pro 本机运行

整理日期：2026-11-29。上游基线：`debpalash/VoiceStudio@bfdd33ac4`（`0.5.9-beta.11`）。

## 当前结构

- Pro：`/Users/mesay/AI/VoiceStudio`，Python 推理与 Electron Web 页面均在本机运行。
- 地址：`http://127.0.0.1:3900`，仅监听本机。
- 模型：保留 Mini 的 `/Users/zhao/.cache/huggingface/hub` 与 `/Volumes/Samsung/mac-models/huggingface/hub`。
- Pro 通过现有 SMB 挂载 `/Volumes/zhao`、`/Volumes/Samsung` 读取权重，不复制到本机。
- 模型目录索引：`~/Library/Caches/VoiceStudio-Pro/huggingface/hub/models--*`，各项是指向共享目录的软链接。同名模型优先使用 Mini 内置盘缓存。
- 数据：`~/Library/Application Support/VoiceStudio-Pro`，迁移 Mini 的声音、历史、配音工程和设置。本机原有 `OmniVoice` 数据目录保留。
- 启动：`~/Library/LaunchAgents/com.mesay.voicestudio-pro.plist` → `.venv/bin/python deploy/pro-local/start.py`；终端也可运行 `start.sh`。
- 日志：`~/Library/Logs/VoiceStudio-Pro/`。

## 使用与启停

先在 Finder 挂载 `smb://192.168.0.199/zhao` 和 `smb://192.168.0.199/Samsung`，再打开本机地址。Mini 必须开机并可访问，但不承担 VoiceStudio 推理。

```bash
# 状态
launchctl print gui/$(id -u)/com.mesay.voicestudio-pro
curl --noproxy '*' -fsS http://127.0.0.1:3900/health

# 重启（中断正在执行的任务）
launchctl kickstart -k gui/$(id -u)/com.mesay.voicestudio-pro

# 停止
launchctl bootout gui/$(id -u)/com.mesay.voicestudio-pro

# 再启动
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.mesay.voicestudio-pro.plist
```

固定使用 MPS、OmniVoice TTS 和 MLX Whisper。Hugging Face/Transformers 设为离线，只使用已有权重；未安装模型不会自动下载。需要新增模型时，先将权重下载到 Mini 的缓存，再运行 `.venv/bin/python deploy/pro-local/link-models.py` 登记索引并重启服务。共享断开时先恢复 Finder 挂载，再重启；脚本拒绝回退到本机下载。

设置 → 凭据中的令牌保存和“立即测试”允许显式访问 Hugging Face 官方账号接口；不会解除模型离线保护。修复前的 `OfflineModeIsEnabled` 被面板显示成“验证失败”，不表示令牌本身无效。

2026-11-29 已重启服务并在浏览器实际点击保存和“立即测试”，显示账号与 Active；34 项令牌相关测试和 9 项 CJK 检查通过。普通刷新只读取配置状态，需点击“立即测试”重新显示验证结果。

启动项直接使用 Python 读取共享文件；不能改为后台 shell 中的 `cat` 读取，因为本机 macOS 网络卷权限检查曾拒绝该进程访问。

## 已验证结果（2026-11-29）

- Pro 实际进程使用 MPS，并打开 `/Volumes/zhao/.cache/huggingface/hub/…/blobs/…` 权重。
- 3.04 秒中文克隆语音，热启动推理耗时 3.07 秒；MLX Whisper 回读为“語音服務已經遷移到本機運行”。
- 新会话首次请求含共享盘冷加载，合成阶段共约 156 秒；后续完整生成请求约 8 秒。冷加载结果不能当作热启动推理性能。
- Electron Web 构建及语言校验通过，浏览器已进入工作台并显示本机引擎就绪。
- Mini 的 `bun run dev:web` 进程树已停止，3900 端口关闭；无 VoiceStudio 自启动或 cron 项，`~/AI/VoiceStudio` 已删除，移除项目文件约 3.8 GB。
- Mini 两处模型和原始应用数据均保留；迁移前后的 Mini 历史记录数量与最新时间一致。
- 删除 Mini 项目后再次生成成功：3.66 秒音频，推理 3.45 秒，请求共 3.58 秒。
- 用户完成 HF 仓库访问授权后，已将 pyannote 3.1、segmentation 3.0 和 wespeaker 权重下载到 Mini Samsung 缓存并登记共享索引；Pro 离线加载与 3.66 秒单人语音识别通过，面板显示“识别说话人：可用”。此测试不代表多人识别准确率已验证。
- 详细验证回执与保留的 Mini fork 补丁在本机 `.local-verification/`，不纳入版本控制。

## 更新

```bash
cd /Users/mesay/AI/VoiceStudio
git status --short  # 有修改时先保留，不能 reset --hard
git fetch upstream main
git rebase upstream/main
uv sync --locked --python 3.11
bun install --frozen-lockfile
bun run build:web
launchctl kickstart -k gui/$(id -u)/com.mesay.voicestudio-pro
```

本机部署文件和 `FORK.md` 是本 fork 的独立配置；上游更新不应移除它们。此次迁移只更新本机，不推送 GitHub。

## 回退边界

旧 Pro 提交保存在 `backup/pro-before-migration-20261129`。Mini 原数据留在 `~/Library/Application Support/OmniVoice`，模型原地保留。删除 Mini 代码前，保存其独有 fork 提交和原启动命令；仅在 Pro 真实合成及页面验证通过后执行删除。恢复时应先停 Pro，在 Mini 重新检出代码、恢复依赖并使用原数据启动；不要同时操作同一份数据库。
