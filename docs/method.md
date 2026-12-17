# 实验方法与边界 / Methods and limits

[中文正文](../README.md) · [English article](../README_EN.md)

## 2026-12-17 · Windows · UTC+8

GW 1.6.4 的随附内核自报 Mihomo Meta 1.10.0。Clash Verge Rev 为 2.6.0，未单独记录其内核构建号。节点简称 09 和 13 均指 Basic 美国 BGP 系列 VLESS。23 ms 为当日 GW 界面文字记录，未保存原始截图或对应请求。云端接入机房只对应 Cloudflare trace 请求。

GW 1.6.4 bundled a core identifying itself as Mihomo Meta 1.10.0. Clash Verge Rev was 2.6.0. Its core build was not recorded separately. Both routes were Basic US BGP VLESS entries. The 23 ms value is a transcription of the UI, without a captured response or original screenshot. The Cloudflare location applies only to its trace request.

## 数据索引 / Data map

| File | Filter | Requests | Meaning |
|---|---|---:|---|
| [early.csv](../experiments/early.csv) | 13 · curl | 4 | Earlier HTTP HEAD sequence, curl time_starttransfer |
| [samples.csv](../experiments/samples.csv) | 09 · pair 1–3 per core and scheme | 24 | Main comparison |
| samples.csv | GW · HTTP · 09 pairs 4–13, 13 pairs 1–10 | 40 | Follow-up |

数据从本机终端结果转录，主表每行是一对请求。pair 在各节点、内核和协议组合内编号。first_ms 含本机代理建连、CONNECT 和可能的 TLS 握手。reuse_ms 是第二次请求的耗时。计时从发起请求到读完响应头，单位毫秒，保留一位小数。两个 status 列是对应的 HTTP 状态码。早期 curl 采用首字节计时，独立保存。界面读数、内核历史和目标不同的请求不并入主表。

Transcribed from terminal output. Each row is one pair, numbered within node, core and scheme. first_ms includes connecting to the local proxy, CONNECT and TLS where applicable. reuse_ms covers the second request. Python measured elapsed time through receipt of headers, rounded to 0.1 ms. The status columns record each response. The earlier curl series used time to first byte. UI values, core history and other targets are excluded.

## 复测 / Replication

```sh
python experiments/report.py
python experiments/probe.py 7890
```

第一条离线检查 CSV、打印统计并重绘四幅 SVG。第二条使用现有本机代理。先固定节点，再分别运行每个内核。脚本不负责启动内核。通过 127.0.0.1 发 CONNECT 到 www.gstatic.com 的 80 或 443 端口，路径为 /generate_204。不跟随重定向。每组发三对 HEAD，首个请求失败可能减少样本。HTTP 代理可能禁止 CONNECT 到 80。脚本只对第二次复用且状态为 204 的请求求中位数，输出有效数量。复用仅在客户端套接字上判断，无法观测隧道另一端。补测使用同一 pair 函数，每条线路单独运行 10 次 HTTP，两条线路并行。

The first command checks the CSV files offline and regenerates four SVGs. For the second, start each core separately and pin the route yourself. It uses CONNECT via 127.0.0.1 to www.gstatic.com on port 80 or 443 and sends HEAD to /generate_204 without following redirects. Three pairs per scheme are attempted. A failed first request may reduce the count. Some proxies block CONNECT to port 80. Only reused second requests returning 204 enter the printed median. Socket identity establishes reuse only on the client side. The follow-up ran ten HTTP pairs per route in parallel across routes with the same pair function.

顺序测试、每组仅三对、网络负载未知。不能用这些数字给内核排名。脚本复现的是应用层对照方法，无法重放历史 UI 测速。The runs were sequential, small and subject to changing load. They cannot rank cores or replay the original UI event.

## 光速下限 / Physical lower bound

以北京 (39.90° N, 116.40° E) 和洛杉矶 (34.05° N, 118.24° W) 为近似参考点。假设球形地球，忽略海拔。Use approximate city reference points on a sphere. Angles in the calculation are in radians.

```text
R = 6371 km
cos θ = sin φ₁ sin φ₂ + cos φ₁ cos φ₂ cos(λ₁ − λ₂)
chord = R × √(2 − 2 cos θ) ≈ 9049.0 km
minimum RTT = 2 × chord / 299.792458 km per ms ≈ 60.37 ms
23 ms × 299.792458 km per ms / 2 ≈ 3447.6 km
```

参考 / References · [JPL planetary radii](https://ssd.jpl.nasa.gov/planets/phys_par.html) · [NIST speed of light](https://physics.nist.gov/cgi-bin/cuu/Value?c) · [Mihomo URLTest](https://github.com/MetaCubeX/mihomo/blob/Meta/adapter/adapter.go#L237-L262)

这只是给定两端的物理下限。城市坐标不能定位实际请求。This lower bound assumes those endpoints. It cannot locate the original responder.


## 补充数据 / Additional series

- [downloads.csv](../experiments/downloads.csv) · 整轮平均 Mbps = 实收字节 × 8 ÷ 秒 ÷ 10⁶。四连接及 OVH 末轮用时从记录的整轮速率反算，含脚本开销。OVH 末轮 curl 自身为 2.896552 秒（28.96 Mbps），整轮约 2.92 秒（28.73 Mbps）。Whole-request averages, including incomplete downloads. The parallel run and final OVH elapsed times are reconstructed from recorded wall-clock rates. The final curl transfer alone took 2.896552 s (28.96 Mbps).
- [regions.csv](../experiments/regions.csv) · 通过 Mihomo 分节点调用 Google HTTPS 204，每条四次。Four HTTPS checks per route, using the Google 204 endpoint.
- [failover.csv](../experiments/failover.csv) · 从候选列表头部模拟禁用 0～4 条。先做 0、2、3，后补 1、4。000 表示没有收到 HTTP 响应。告警列是按健康数量和地区推导的预期分类。Disabled prefixes were tested in separate starts, 0/2/3 first and 1/4 later. 000 means no HTTP response. Alert states are expectations, not recorded popups.
- [six.csv](../experiments/six.csv) · 第二次 GW 窗口记录，每条显示值重复写入三行，只算一次。两条线路并行，每条用单独的 GW 内核依次对 www.gstatic.com/generate_204 发三对 HTTPS HEAD。13 号三次 TLS 失败后都没发第二次。Each UI value is repeated for reference. Two routes ran concurrently, with a separate GW core per route. Failed pairs have no second request. These attempts are separate from the 64 completed requests above.
