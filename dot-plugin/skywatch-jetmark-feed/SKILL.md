---
name: skywatch-jetmark-feed
description: Refresh the SkyWatch JetMark subscription file (jetmark.json) in a cloud environment when the user's computer is off. Use for scheduled or manual SkyWatch/JetMark feed updates, and to check whether the last feed is still valid for today.
---

# SkyWatch · JetMark feed update（云端 / dot 用）

你在一台云端机器上。**这台机器不需要用户电脑在线**。目标：让
`https://raw.githubusercontent.com/deliciouskfc/skywatch-jetmark-feed/main/jetmark.json`
保持是「今天 + 明天」的 SkyWatch 订阅快照，手机飞见「每日同步 → 设置授权 JSON 订阅」就能读到最新。

## 固定信息

- 仓库：`https://github.com/deliciouskfc/skywatch-jetmark-feed`（public）
- 生成器：仓库根 `update_feed.py`（只用 Python 标准库）
- 输出：仓库根 `jetmark.json`（≤4 MB，≤16,000 条，≤31 个资料日）
- 订阅地址（手机里填）：
  `https://raw.githubusercontent.com/deliciouskfc/skywatch-jetmark-feed/main/jetmark.json`
- 所需凭据：`JETMARK_TOKEN` —— JetMark 登录态 Bearer token（48 位十六进制，约 48 hex）。
  **只在环境变量/Actions Secret 里用，不要写进仓库、Issue、聊天正文或日志。**
  仓库 Actions Secret 名：`JETMARK_TOKEN`。
- 数据源：`https://jetmark.xyz/api/airports`（公开）+ `https://mini-api.jetmark.cn/v1/flights?airport=XXX&date=YYYY-MM-DD`（Bearer；只用今天和明天，UTC+8）。

## 做一次更新

```bash
cd skywatch-jetmark-feed   # 如没有：gh repo clone deliciouskfc/skywatch-jetmark-feed
python3 update_feed.py     # 读 ENV JETMARK_TOKEN，重写 jetmark.json
git diff --stat -- jetmark.json
# 只有内容变了才提交
git add jetmark.json && git commit -m "Update JetMark feed $(date -u +%FT%TZ)" && git push
```

`update_feed.py` 会：
- 取公开机场表 + 今天/明天全部机场的 `/v1/flights`
- 过滤非法值/重复（同 day+airport+number+direction 唯一）
- 写 `jetmark.json`（SkyWatch `parseFlightPack` 英文键格式）
- 输出 `{"rows":…,"bytes":…,"dates":[…],"skipped":…}`；失败非零退出。

成功标准：打印的 `dates` 含今天（UTC+8），`rows` > 0，`bytes` < 4 MB，且 `git push` 成功。

## 失败怎么办

- **401/403**：JetMark token 失效。让用户在他的电脑上重新登录 JetMark，运行
  `jetmark-connector\tools\extract_jetmark_token.py` 取得新 token，然后在 GitHub 仓库
  Settings → Secrets → Actions 更新 `JETMARK_TOKEN`。不要尝试用别的账号/绕过。
- 某个机场超时：脚本会跳过；如果全部失败就退出非零。**不要删除旧的 jetmark.json**。
- `raw.githubusercontent.com` 的缓存最大 5 分钟，刚提交后手机马上拉可能还是上一版；等 5 分钟。
- 订阅文件只有「发布时的今天+明天」。隔天未更新时手机校验会失败（“缺少今天或明天”），
  所以需要每天至少成功跑一次（建议每 20–30 分钟）。

## 定时运行（电脑关机也跑）

优先方案：GitHub Actions（仓库里的 `.github/workflows/update-feed.yml`，每 20 分钟）已写好；
如果 workflow 还没在仓库，问用户是否允许创建（需要 gh 的 `workflow` scope，或网页新建）。

备选：让 dot 自己建一个 **Scheduled task**：每个工作日 06:00–23:40 每 20 分钟跑一次上面的“做一次更新”；
先把 `JETMARK_TOKEN` 放进本任务可读的环境（不要贴到对话里）。完成后简短报告：日期、行数、提交是否成功。
失败时报告 HTTP 状态和下一步（“需要更新 JETMARK_TOKEN”），保留旧文件。

## 不做

- 不修改 SkyWatch 源码/APK、不操作 GitHub Secret 之外的 AI 账号、不读取用户聊天、不发布 token。
- 不把其他航班数据源混进这个文件；这个文件只放 JetMark `/v1/flights` 的公开字段。
