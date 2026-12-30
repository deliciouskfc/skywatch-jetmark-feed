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

- **GitHub Actions（云端，已启用）**：`.github/workflows/update-feed.yml` 每天北京时间 06:00–23:40
  每 20 分钟在 ubuntu runner 上跑 `update_feed.py`；先校验（日期/行数/大小/错误为 0）才提交，失败保留旧文件。
  电脑关机也会继续。Secret `JETMARK_TOKEN` 于 22:41 设置；首次成功 run 52773536381（22:51）：
  12-30/12-31，8,588 行，2,044,705 字节，commit `d0d173b`。
- 电脑上的 `jetmark_realtime.py` 现在只做本地实时 SQLite（`--publish-repo` 默认空，不推 feed），
  避免和 Actions 抢 push；如确要本机推送需显式传 `--publish-repo deliciouskfc/skywatch-jetmark-feed`。
- JetMark 登录 token 只放在仓库 Settings → Secrets → Actions（`JETMARK_TOKEN`），不在文件里。
  token 失效（401/403）时 workflow 失败，需要电脑重新打开 JetMark 并用
  `tools/extract_jetmark_token.py` 取新 token 后再 `gh secret set`。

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
