# A US proxy in 23 ms? I’ll take Einstein’s side for now

[中文](README.md) · [Methods](docs/method.md) · [Routing and alerts](routing/guide.md) · [Recalculate](experiments/report.py)

I started the evening with two questions. Where did my new route exit, and how fast could I download a file? A few hours later I was deliberately breaking my own routes.

On December 17, after some time away from GW, I bought its cheapest plan. Several US entries looked implausibly fast, and the pattern kept coming back. I could misread one row. But several? Was Einstein taking the night off?

Keep two numbers in mind. **Clash initially picked US 13, with 37 and 39 ms in its history. Later, GW’s own app showed US 09 at 23 ms.** Mixing up the route numbers nearly gave me an answer I hadn’t earned.

## What did I actually buy?

Windows was using Clash Verge Rev 2.6.0 in rule mode. I tested only one tier, so there is no price comparison. The direct IP geolocated to Beijing. Route 13’s exit geolocated to Los Angeles and Cloudflare reported US / LAX. Then I downloaded the same 10 MiB file from OVH three times.

| Run | Received | Elapsed | Average |
|---|---:|---:|---:|
| 1 | 10 MiB | 3.97 s | 21.13 Mbps |
| 2 | 1.42 MiB before timeout | 16.00 s | 0.74 Mbps |
| 3 | 10 MiB | 2.92 s | 28.73 Mbps |

Four parallel Cloudflare transfers averaged about 3.42 Mbps combined. Two 1 MB uploads averaged 1.72 and 1.38 Mbps over the full requests. [Download log](experiments/downloads.csv). The clock included setup and waiting. Timeouts count only bytes received. These samples can’t separate route congestion from server load.

What stopped me was the gap between about 217 ms on a reused connection to Google and thirty-something in Clash. Then I saw 23 ms in GW. Time to dust off high-school physics.

## Let’s give light a shortcut

IP geolocation put my direct connection in Beijing. On route 09, Cloudflare reported a US exit and its LAX location. That gives us two cities for a thought experiment. Where the original latency probe actually ended is still an open question.

Suppose the signal had to travel from Beijing to Los Angeles and back. Give it the speed of light in a vacuum, zero processing time and permission to tunnel straight through Earth. The chord is about 9,049 km. The round trip still takes **60.4 ms**. With a 23 ms budget, light would have to turn around after just 3,448 km.

That rules out a full round trip between those cities. So what started the app’s stopwatch, and whose reply stopped it?

## I found a 24 ms response and nearly called it a day

Rewind to my first test. Clash Verge Rev 2.6.0 had picked **Basic-美国-BGP-13**. Its Mihomo history showed 37 and 39 ms.

Was it just measuring the first hop? Five TCP connections to the configured server port took 129, 219, 108, 106 and 190 ms. No match. What if the timer skipped the handshake? Six Google requests over an established HTTPS connection all returned 204 in about 215–233 ms.

I sent four consecutive HEAD requests through a proxy tunnel to the original HTTP target. A successful response here should be 204 No Content.

| Route 13, in order | Status | Time to first byte |
| --- | ---: | ---: |
| First | 204 | 394.5 ms |
| Second | **403** | **23.8 ms** |
| Third | 204 | 418.6 ms |
| Fourth | 204 | 439.5 ms |

Sort by time alone and the refusal wins. [All four readings](experiments/early.csv)

I was ready to write “Mystery solved.” Then I looked at the route numbers. The 23.8 ms refusal came from **13**. The 23 ms display belonged to **09**. I had no response tied to that display, or even to the 37 and 39 ms entries for 13.

## Back to 09, this time with both cores

The saved route 09 parameters matched field for field in GW 1.6.4 and Clash. I ran each bundled core separately on the same machine with that route. Both runs reached Cloudflare at LAX with a US exit. I kept the host and path fixed at `www.gstatic.com/generate_204`. For each core and protocol, I opened three connections and sent two HEAD requests on each.

| Route 09, second requests | Times (ms) | Median (ms) |
| --- | --- | ---: |
| GW · HTTP | 218.8 / 217.4 / 233.2 | 218.8 |
| GW · HTTPS | 286.3 / 209.8 / 209.8 | **209.8** |
| Clash Verge · HTTP | 204.7 / 256.4 / 305.3 | 256.4 |
| Clash Verge · HTTPS | 339.1 / 217.3 / 203.0 | **217.3** |

Including the first requests, that made 24. I then ran ten more HTTP pairs per route on 09 and 13 with the GW core, adding 40 requests. **All 64 returned 204. None finished in under 30 ms.** The 403 belongs to the separate, earlier test.

I thought switching clients would settle it. Yet even GW’s own core took about 210 ms for the median reused HTTPS request. Now I wanted to know when and how the app had obtained that 23 ms reading.

## Three clues, one missing timestamp

1. GW’s saved auto-selection and fallback groups and the original Clash subscription shared an HTTP test URL. Neither GW group explicitly specified an expected status.
2. That day’s GW log recorded three failed second HEAD requests on 09. Two connections closed and one timed out. [Upstream Mihomo](https://github.com/MetaCubeX/mihomo/blob/Meta/adapter/adapter.go#L237-L262) shows how the second request and status check work with unified delay. Bundled builds may differ.
3. When I checked, GW’s saved state said disconnected. Clash handled the system proxy. GW still displayed 23 ms without a corresponding sample time. A retained reading might explain why a number stayed on screen. It wouldn’t explain how it got there.

I can’t link those log entries to the displayed value or infer anyone’s intent from them.

## A good 55 ms sent my AI traffic to the wrong place

I kept the subscription’s 24-hour auto-selection and two-hour fallback intervals. In the Clash Verge profile script I changed the original HTTP checks to these settings and saved the HTTPS address as the manual test default. This endpoint is supposed to return 204.

```yaml
url: https://www.google.com/generate_204
expected-status: 204
```

Route 13 came back at 210 and 209 ms. The host, scheme and status requirement changed together. Auto Select moved to Hong Kong SSR, then Hong Kong Residential 01. The latter showed 57 and 53 ms. Three warm Google requests took **55.7, 55.9 and 55.0 ms**.

I was about to call it a night when I saw ChatGPT connections going to Hong Kong too. Didn’t I already have an AI group?

```text
ChatGPT / Claude / Gemini → AI → Foreign traffic → Auto Select → Hong Kong
```

GW’s site offered separate service switches. My account had zero custom groups. The subscription already identified many service domains, but my AI selector led straight back to the ordinary pool. **Hong Kong had won the race to Google. I wanted to use something else.**

## Japan looked like a compromise. I ran four rounds.

I wanted to keep GPT and Claude off Hong Kong and avoid the higher US delay. Gemini’s web and developer products can have different regional availability. I kept all three in one Japan-first group for this experiment. [All eight routes](experiments/regions.csv)

| Route | Four HTTPS checks (ms) | Decision |
|---|---|---|
| Japan 01 | 157 / 104 / 111 / 107 | First choice |
| Japan 02 | 144 / 109 / 107 / 148 | Same-region backup |
| Singapore 01 | 341 / 191 / 155 / 284 | After both Japan routes |
| Singapore 02 | 198 / 159 / 153 / 153 | Excluded after a later isolated check failed |
| US 13 | 212 / 211 / 208 / 221 | Slower but consistent in this sample |

Singapore 02 looked good on paper. Later it returned no response for the exit check or any of the three homepages. I left it out for now. One failure doesn’t make a route permanently unusable.

### The rule I could actually verify

1. Keep the subscription’s domain list. Put additional OpenAI, Claude, Gemini and API matches ahead of broader rules. Apply them in a profile script so a refresh can regenerate the policy.
2. Leave ordinary traffic on Auto Select. Restrict AI to **Japan 01 → Japan 02 → Singapore 01 → US 13**. No general selector, Hong Kong or direct option. If no names match, the script generates a REJECT-only group.
3. Use ordered Mihomo fallback with active checks every 300 seconds and a five-second timeout. The first healthy entry wins even if a later one happens to be faster.

After reload, new connections to ChatGPT, Claude, Gemini and their API hosts went to Japan 01. Ordinary Google traffic still went to Hong Kong. Some old WebSockets remained on the previous route until I closed them individually and verified there were no old Hong Kong AI connections left.

## What happened when I took the routes down?

I started separate temporary cores and replaced the first few server addresses with unused loopback ports. Each row is an independent startup followed by checks and new requests. These runs do not measure recovery time for a live session. [Results](experiments/failover.csv)

| Disabled | Selected / location | GPT / Gemini homepages | Expected alert |
|---|---|---|---|
| None | Japan 01 · NRT | 200 / 200 | None |
| Japan 01 | Japan 02 · NRT | 200 / 200 | None |
| Both Japan routes | Singapore 01 · SIN | 200 / 200 | Backup region |
| Plus Singapore | US 13 · LAX | 200 / 200 | Last route |
| All four | Still named Japan 01, zero healthy | No HTTP responses | All down |

**That last row is why I wanted a popup.** The selector still had a name to show me when nothing worked. The table shows two command-line homepage checks. These homepage checks cannot establish whether sign-in, chat or uploads work.

### Who switches, and who warns me?

The stock core switches routes. A Windows helper checks roughly every minute. When the first choice is selected and all entries look healthy, it probes just that choice. Otherwise it checks candidates in parallel. It retries an abnormal reading after about 12 seconds and alerts after two identical abnormal states, suppressing repeats. A two-minute startup grace applies only to unreadable core status. I registered the local helper at login and verified single-instance operation. I did not reboot or trigger every real popup.

The helper still probes Google for 204. **It can miss a GPT-only outage.** The [public examples](routing/guide.md) use aliases that must be replaced. I tested the selection outcomes and alert classifications separately.

I considered a local model. There’s even a community [Smart / LightGBM experiment](https://github.com/vernesong/mihomo/releases/tag/LightGBM-Model). But how could a model trained on probe latency alone tell whether I could hold a conversation? I’d first measure per-service success, jitter and switching cost. No model or replacement core went into this build.


## Just as I was writing this up, GW picked the US again

In the first GW snapshot, only one of 13 Basic US BGP entries fell below 30 ms. Both the group and row 09 said 23 ms. I counted that once. A separate “optimized” 09 said 187 ms.

After another test in GW, the selector showed **10 at 27 ms**. Six consecutive rows stood out. I checked each with the GW core on its own, using HTTPS shortly afterward. [All 18 attempted pairs](experiments/six.csv)

| Basic US BGP | GW display (ms) | Three reused HEAD requests (ms) | Median (ms) |
|---|---:|---|---:|
| 08 | 30 | 202.9 / 205.3 / 250.9 | 205.3 |
| 09 | 28 | 229.2 / 264.9 / 221.7 | 229.2 |
| 10 | 27 | 212.2 / 236.8 / 206.1 | 212.2 |
| 11 | 27 | 244.1 / 204.6 / 232.7 | 232.7 |
| 12 | 31 | 249.4 / 207.4 / 198.9 | 207.4 |
| 13 | 42 | Three TLS failures | n/a |

The first five reported US / LAX and returned 204 for all 30 requests. Route 13 returned no exit information. TLS failed on the first request of all three pairs. The same route that worked as a backup earlier was now unreachable in this test. Eligibility needs periodic review.

Rows 01–07 showed VMess, six at 209–255 ms and one timeout. Rows 08–13 showed VLESS, all at 27–42 ms. That boundary is worth checking. Routes, entry points, time and protocol varied together, so it cannot establish a protocol effect.

Even with Clash out of the test path, the gap remained. The app and the later probe may have timed different events at different times. **I could reproduce the discrepancy. I couldn’t replay the app’s original measurement.**

I had my download figures, a shortlist for each use case and a warning when routes ran out. I still couldn’t say what those first 23 milliseconds had measured.

## A question for the GW team

What starts and stops the timer for rows 08–13? Do both sets of rows use the same target and procedure? Do the group and route share a sample? If a second request returns 403, times out or disconnects, which value enters the ranking?

A tooltip with the target, sample time, status and whether a previous value was reused would tell me where to look next time.

## Try it

Pin a route and confirm both protocols use it. With Python 3.9+, replace 7890 with your local HTTP or mixed proxy port. The script sends up to 12 HEAD requests through that proxy to the Google host above. It reads no account or subscription data. Restore your selection afterward.

```sh
python experiments/probe.py 7890
```

For an offline check, run `python experiments/report.py`. See [methods and caveats](docs/method.md). If you share results, include versions, times, status codes and timings. Leave out IPs, credentials and subscription URLs.

*One small contributor to open source. Still no evidence against relativity.*


## Figures

![Maximum one-way reach in a 23 ms round trip compared with the chord between Beijing and Los Angeles](images/light-en.svg)

![Three reused requests per setting, with a separate reference line for the GW display](images/comparison-en.svg)
