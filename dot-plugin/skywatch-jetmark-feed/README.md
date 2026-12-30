# SkyWatch JetMark Feed · dot / Codex 插件

给 **ChatGPT dot**（云端有自己电脑的助手）或 **Codex CLI** 用的技能包：
在用户电脑关机时，云端继续把 SkyWatch 的 JetMark 订阅文件刷新。

## 包含

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 技能正文：目标、固定网址、步骤、失败处理、定时建议 |
| `dot-task.md` | 直接粘给 dot 的一段任务说明（最简单） |
| `update_feed.py` | 独立生成器：读 `JETMARK_TOKEN`，调 JetMark，写 `jetmark.json` |
| `.claude-plugin/plugin.json` / `.codex-plugin/plugin.json` | Codex/Claude 风格插件清单 |

## 交给 dot（推荐）

1. 把 `SKILL.md` 和 `dot-task.md` 的内容贴给 dot（或把整个文件夹作为附件上传），说：
   “按这份 SKILL 和任务说明，建立每 20 分钟的定时任务，更新这个订阅文件。”
2. dot 需要能访问 GitHub 仓库 `deliciouskfc/skywatch-jetmark-feed` 的写权限（让它用云端浏览器登录你的 GitHub，或你给它一个只限该仓库的 fine-grained token）。
3. 把 JetMark token 放到 dot 任务的环境变量 `JETMARK_TOKEN`（**不要在聊天里粘 token**）。
4. 它成功后，手机上的 SkyWatch 1.9.0 只要订阅了
   `https://raw.githubusercontent.com/deliciouskfc/skywatch-jetmark-feed/main/jetmark.json`
   就会在下次同步时拿到新文件。

## 在 Codex CLI 里加载

```powershell
codex plugin marketplace add <这个文件夹的绝对路径>
# 或在 Codex 里 /plugins 选择 skywatch-jetmark-feed，然后新对话 $skywatch-jetmark-feed ...
```

Codex 本地也能跑 `update_feed.py`；不过电脑关机时只有 dot 的云端任务或 GitHub Actions 才能继续。

## 两种无人值守路线

- **GitHub Actions**：仓库已有 `update_feed.py`；把 `jetmark-connector/github_feed/.github/workflows/update-feed.yml`
  放进仓库并设 Secret `JETMARK_TOKEN` 即可（当前 `gh` token 缺 `workflow` scope，所以还没启用）。
- **dot 定时任务**：按 `dot-task.md`。dot 在云端有自己的电脑，即使你的电脑关机也能执行。
  它不需要你电脑保持开机；只要 token 还有效、dot 的定时任务还在。

## 注意

- token 是登录凭据，只放环境变量/Secret，不进仓库/日志/聊天；
- 订阅文件只保留「发布时的今天 + 明天」；每天至少成功更新一次；
- 旧 `jetmark.json` 不要删；更新失败时保留旧文件；
- 这个插件只管 `jetmark.json`（手机订阅快照），不负责打 APK 或改 SkyWatch 源码。
