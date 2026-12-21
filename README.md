# 体育频道节目单

在 APTV「EPG 地址」中添加下方 XMLTV 链接，保存后刷新节目单，并开启自动加载。原有直播订阅地址保持不变。

```text
https://raw.githubusercontent.com/shearer729/hup-epg/main/hup.xml
```

[压缩版 XMLTV](https://raw.githubusercontent.com/shearer729/hup-epg/main/hup.xml.gz) · [各台覆盖明细](coverage.csv) · [上次生成结果](status.json) · [更新记录](../../actions/workflows/refresh.yml)

GitHub Actions 每天北京时间 08:15 计划更新，实际发布时间受队列与上游数据影响。所有时段都带有 +0800 时区。节目表仅提供节目名称与时间，不含电视直播源。

## 频道匹配

121 个体育频道对应 176 个名称。英超 TV、Now 英超和 NowSports 英超共用主台节目。英超 1 至 7 台按编号单独匹配。只在相同频道和起止时间一致时补充对阵。比赛专用台可能只发布等待提示。地区版本见覆盖明细。HKC 18 跑马台、88 跑马台及 TVB 体育暂时保留空白。

## 数据与更新

主要来源为 [EPG.pw](https://epg.pw/)、[EPGShare](https://epgshare01.online/epgshare01/)、[爱尔达](https://eltaott.tv/channel/program_detail)、[MyVideo](https://www.myvideo.net.tw/myvideo-tv/channel/dazn/)、[Astro](https://www.astro.com.my/content/channels/Stadium-Astro-457)、[五星体育](https://epg.wwwsta.com/channel/164/) 和 112114。上游预告天数各异，部分外语节目保留原名。缺少新时段的频道会沿用上次尚未过期的节目。若新数据大面积缺失或英超主台或 1 台没有有效时段，工作流将停止发布，保留上次成功版本。

维护时先运行 `python3 sources.py`，再运行 `python3 build.py`。需要 Python 3.9+、curl，可选 ICU 的 uconv。频道映射按 channels.json 的顺序编号。可从 Actions 页手动运行 Refresh XMLTV。
