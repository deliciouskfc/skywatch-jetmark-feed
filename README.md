# SkyWatch JetMark 每日订阅源

这是给 **SkyWatch 1.9.0+** 的「每日同步 → 设置授权 JSON 订阅」用的公开航班快照。
数据来源：JetMark 小程序登录态 `/v1/flights`（公开航班信息，不含账号、token 或截图）。

**订阅地址（直接复制）**

```
https://raw.githubusercontent.com/deliciouskfc/skywatch-jetmark-feed/main/jetmark.json
```

## 手机上怎么填

1. 打开飞见（Android 1.9.0 或电脑版 1.9.0）。
2. 「每日同步」→「设置授权 JSON 订阅」→ 粘贴上面的地址。
3. 保存后点刷新/等待：会显示文件中的 2 个资料日（当天 + 次日预告）的机场、航班、彩绘和稀有度。
   手机端不要求电脑开机或同一 Wi-Fi；Android 的 JobScheduler 每 6 小时检查一次（同一天已下载则不重复），
   也可以随时手动刷新（约 60 秒内）。

说明：这是「每日快照」，不是逐分钟实时。需要看分钟级变化时用电脑版连 `jetmark_realtime.py`。

## 谁在更新它

- **现在**：电脑上的 `jetmark-connector\jetmark_realtime.py` 每次成功同步（发布最多每 10 分钟一次）
  会通过 GitHub API 更新本仓库的 `jetmark.json`。手机读取这个文件不需要电脑在线。
- **可选的云端更新（未启用）**：`update_feed.py` 已在本仓库；把
  `jetmark-connector\github_feed\.github\workflows\update-feed.yml` 加进来、设置本仓库的
  Actions Secret `JETMARK_TOKEN` 后，GitHub Actions 会每 20 分钟在云上生成新的 `jetmark.json`，
  那时连电脑都不用开。目前自动上传 workflow 文件失败：本机 `gh` 登录的 OAuth token 只有
  `gist, read:org, repo` 权限，缺 `workflow` scope（需要 `gh auth refresh -s workflow`）。
- JetMark 登录 token 只应放在仓库 Settings → Secrets → Actions（`JETMARK_TOKEN`），不在文件里。
  token 失效后需要重新从电脑微信更新这个 secret 或把 `workflow` 权限补上。

## 字段

`day`（资料日期）, `airport`（IATA 三字码）, `number`（航班号）, `direction`（arrival/departure）,
`time`（本场时刻 HH:MM）, `reg`（注册号）, `type`（机型）, `other`（对端）, `carrier`（航司）,
`paint`（涂装/外观）, `category`（paint/sticker/special）, `grade`（极少/稀有/少见/常见/普通/数据不足）,
`stamp`（空）。同一天同一机场同一航班号同方向唯一。

## 应用内更新

SkyWatch Android **1.9.1** 起：「每日同步 → 飞见更新 → 检查更新」会读本仓库根 `update.json`；
有新 versionCode 就提示下载 `apk/SkyWatch-<version>.apk`，校验 SHA-256 后调系统安装器覆盖安装。

当前：1.9.1，versionCode 10901，24,921,897 字节，
sha256 `d7d5d9646ae1159bdefca5d3b37d5fb3a244eef0af867e6b3003035b71e090a3`（与 1.9.0 同签名，可覆盖安装）。
`update.json` 里有 apk 地址、sha256、notes。以后发新版：上传 `apk/SkyWatch-<新版本>.apk` 并更新 `update.json` 的 version / versionCode / size / sha256 / notes。
