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

- `.github/workflows/update-feed.yml`：每 20 分钟一次 + 可手动触发。
  在 GitHub Actions 的 ubuntu runner 上运行 `update_feed.py`，读取仓库 Secret `JETMARK_TOKEN`
  调 JetMark API，生成 `jetmark.json`，内容变了才提交。
- JetMark 登录 token 只存在仓库 Settings → Secrets → Actions（`JETMARK_TOKEN`），
  不在文件里。token 失效后 workflow 会失败，需要重新从电脑微信更新这个 secret。
- 电脑上的 `jetmark-connector\jetmark_realtime.py`（开启时）也会把订阅文件推到本仓库；两条路
  任一条都能让手机拿到新快照，内容相同不会重复提交。

## 字段

`day`（资料日期）, `airport`（IATA 三字码）, `number`（航班号）, `direction`（arrival/departure）,
`time`（本场时刻 HH:MM）, `reg`（注册号）, `type`（机型）, `other`（对端）, `carrier`（航司）,
`paint`（涂装/外观）, `category`（paint/sticker/special）, `grade`（极少/稀有/少见/常见/普通/数据不足）,
`stamp`（空）。同一天同一机场同一航班号同方向唯一。
