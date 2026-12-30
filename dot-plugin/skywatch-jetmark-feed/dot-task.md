请帮我维护 SkyWatch 的 JetMark 每日订阅文件，在我电脑关机时也继续更新。

订阅地址（手机飞见里填的）：
https://raw.githubusercontent.com/deliciouskfc/skywatch-jetmark-feed/main/jetmark.json

仓库：https://github.com/deliciouskfc/skywatch-jetmark-feed
仓库根有 `update_feed.py`，它只需要 Python 3 标准库。运行前环境里需要有 `JETMARK_TOKEN`
（JetMark 的登录 token；我把它放在这个任务可读的环境/仓库 Secret 里，你绝对不要把它的值发到对话里、
写进文件或提交到仓库）。

每次更新：
1. `git clone`（或 pull）deliciouskfc/skywatch-jetmark-feed
2. `python3 update_feed.py`（默认写 jetmark.json）
3. 核对输出：dates 必须含今天的 UTC+8 日期（以及明天），rows > 0，bytes < 4 MB
4. `git diff -- jetmark.json`；只有变化才 commit（message: “Update JetMark feed <UTC time>”）并 push
5. 用一句短话报告：日期、行数、是否提交成功

请建一个定时任务：每天北京时间 06:00–23:40，每 20 分钟运行一次。也可以接 GitHub Actions
（仓库的 .github/workflows/update-feed.yml 是现成的 workflow 文件，如仓库还没有就问我）。
如果失败：保留旧 jetmark.json，不要删除；告诉我 HTTP 状态。收到 401/403 就说
“JETMARK_TOKEN 过期，需要用户在电脑上重新运行 extract_jetmark_token.py 更新 Secret”。

详细规则见同目录 SKILL.md。
