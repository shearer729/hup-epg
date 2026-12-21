from pathlib import Path
import datetime as dt, xml.etree.ElementTree as ET, json, time, re, html, gzip, subprocess, tempfile, concurrent.futures, functools
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
CACHE.mkdir(exist_ok=True)
TZ = dt.timezone(dt.timedelta(hours=8))


def today():
    return dt.datetime.now(TZ).date()


channels = [None] + list(json.loads((ROOT / "channels.json").read_text()).items())


def save(path, content):
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_bytes(content)
    tmp.replace(path)


S = {}


def put(src, base, keys):
    # Channel numbers follow the fixed order of channels.json, starting at 1.
    for i, k in enumerate(keys.split(), base):
        if k != "-":
            S.setdefault(src, {})[k] = i


put(
    "HK",
    1,
    "410387 410388 410389 410390 410391 410392 415544 415545 410405 397763 368345 368328 368379",
)
put(
    "HK",
    23,
    "410406 410407 - 410395 410396 410397 410398 410399 410400 410401 410402 410384 410385 421332 410420 410421",
)
put("HK", 45, "410414 - 368334")
put("HK", 74, "410403 410404 410408")
put("HK", 110, "430249 410418 430853")
put(
    "HK1",
    1,
    " ".join(
        "Now.Sports.Premier.League." + x + ".hk" for x in "TV 1 2 3 4 5 6 7".split()
    )
    + " MUTV.hk",
)
put(
    "HK1",
    23,
    "Now.Sports.641.hk NBA.TV.hk - Now.Sports.Prime.hk "
    + " ".join("Now.Sports.%d.hk" % n for n in range(1, 8))
    + " Now.Sports.4K.1.hk Now.Sports.4K.2.hk Now.Sports.647.hk Now.Golf.2.hk Now.Golf.3.hk",
)
put("HK1", 45, "Now668.hk")
put("HK1", 74, "beIN.SPORTS.1.hk beIN.SPORTS.2.hk beIN.SPORTS.3.hk")
put("HK1", 111, "Premier.Sports.hk")
put("PH", 25, "582683")
put("TW", 39, "456815 456816")
put("TW", 54, "456575 456818 456812 456813 456817 456814 456819")
put("TW", 65, "370208")
put("TW", 92, "456576 456577")
put("CN", 50, "545936 - - 539746")
put("CN", 64, "545937")
put("GD", 52, "广东体育")
put("MY", 16, "397396 397397 581892 590240 397399 4209 4215")
put("MY", 113, "2552 - 397400 397402 370133 523496")
put("UK1", 14, "SkySp.PL.HD.uk SkySp.Fball.HD.uk")
put("UK1", 43, "SkySp.Golf.HD.uk")
put("UK1", 49, "SkySp.Racing.HD.uk")
put("UK1", 77, " ".join("TNT.Sports.%d.HD.uk" % i for i in range(1, 5)))
put(
    "UK1",
    99,
    "SkySp.Mix.HD.uk SkySpCricket.HD.uk SkySpMainEvHD.uk SkySp.Tennis.HD.uk SkySp.F1.HD.uk SkySp.ActionHD.uk",
)
put("UK1", 109, "SkySp+HD.uk")
put("JP", 42, "10806")
put("JP", 88, "10761 10768 10822 10829")
put("CA", 81, "470446 470401 470389 470915 470513")
put("DE", 86, "76619 76744")
put("US", 44, "464783")
put("US", 94, "465291 465355")
put("US", 105, "465198 465373 - 465108")
put("PE1", 96, "FOX.SPORTS.3.HD.(FoxSports3HD).pe")
put("BR", 107, "523357")
put("IN1", 119, "Red.Bull.TV.in")
put("PEACOCK1", 120, "[PK6].WWE.Network.PEACOCK")
put("PLEX1", 41, "plex.tv.GolfPass.plex")
put("PLEX1", 98, "plex.tv.beIN.SPORTS.XTRA.plex")
put("PLEX1", 121, "plex.tv.UFC.plex")
urls = {
    k: (
        "https://epgshare01.online/epgshare01/epg_ripper_" + k + ".xml.gz"
        if k.endswith("1")
        else "https://epg.pw/xmltv/epg_" + k + ".xml.gz"
    )
    for k in S
}
urls["GD"] = "https://epg.112114.xyz/pp.xml.gz"
urls["MV"] = (
    "https://www.myvideo.net.tw/api/myvideo-tv/program-list?channelIds=dazn,MyVideo-sport1,getwin-sport"
)
urls["ST"] = "https://www.astro.com.my/content/channels/Stadium-Astro-457"
for day in range(7):
    stamp = str(today() + dt.timedelta(days=day))
    urls["EL" + stamp] = (
        "https://piceltaott-elta.cdn.hinet.net/production/json/program_list/program_list_"
        + stamp
        + ".json"
    )
    if day < 3:
        urls["SH" + stamp] = "https://epg.wwwsta.com/channel/164/?date=" + stamp


@functools.lru_cache(maxsize=60000)
def stamp(v, wall):
    d = dt.datetime.fromisoformat(
        v[0:4]
        + "-"
        + v[4:6]
        + "-"
        + v[6:8]
        + "T"
        + v[8:10]
        + ":"
        + v[10:12]
        + ":"
        + v[12:14]
    )
    # epg.pw exports Beijing wall time with +0000. Compare HK against the UTC simulcast.
    if wall or len(v) < 19:
        return int(d.replace(tzinfo=TZ).timestamp())
    return int(
        dt.datetime.fromisoformat(d.isoformat() + v[-5:-2] + ":" + v[-2:]).timestamp()
    )


def extract(k, path):
    rows = defaultdict(list)

    def add(i, a, b, t, sub=""):
        t = " ".join((t or "").split())
        if re.search(
            r"(?i)://|www[.]|[.]m3u8|token=|password=|[.]m3u\b", t + " " + sub
        ):
            return
        if t and a < b and b > time.time() - 90000 and a < time.time() + 8 * 86400:
            rows[i].append([int(a), int(b), t, sub.strip()])

    with open(path, "rb") as fd:
        sig = fd.read(2)
        fd.seek(0)
        f = gzip.GzipFile(fileobj=fd) if sig == b"\x1f\x8b" else fd
        if k in S:
            wall = not k.endswith("1") and k != "GD"
            known = S[k]
            for _, el in ET.iterparse(f):
                if el.tag != "programme":
                    continue
                idx = known.get(el.get("channel"))
                if idx and el.get("stop"):
                    add(
                        idx,
                        stamp(el.get("start"), wall),
                        stamp(el.get("stop"), wall),
                        el.findtext("title"),
                        el.findtext("sub-title") or "",
                    )
                el.clear()
        elif k == "MV":
            for ch in json.load(f)["data"]["tvChannelList"]:
                i = {"dazn": 97, "MyVideo-sport1": 62, "getwin-sport": 61}.get(
                    ch["tvChannelId"]
                )
                if i:
                    for e in ch["tvProgramList"]:
                        add(
                            i,
                            e["startTime"] // 1000,
                            e["endTime"] // 1000,
                            e["programName"],
                        )
        elif k == "ST":
            data = json.loads(
                re.search(
                    r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',
                    f.read().decode(),
                    re.S,
                )[1]
            )
            for day in data["props"]["pageProps"]["channelDetails"][
                "schedule"
            ].values():
                for e in day:
                    add(
                        114,
                        dt.datetime.fromisoformat(e["eventStartMyt"]).timestamp(),
                        dt.datetime.fromisoformat(e["eventEndMyt"]).timestamp(),
                        e["title"],
                    )
        elif k.startswith("EL"):
            data = json.load(f)
            for i, num in enumerate("101 105 110 115 540 541 542 543".split(), 66):
                for e in data.get(num) or []:
                    add(i, e["start_time"], e["end_time"], e["program_desc"])
        elif k.startswith("SH"):
            page = f.read().decode()
            if "五星体育" in page and "?date=" + k[2:] in page:
                for a, b, t in re.findall(
                    r'<td class="t">(\d\d:\d\d)\s*-\s*(\d\d:\d\d)</td>\s*<td>([^<]+)',
                    page,
                ):

                    def ts(x):
                        return dt.datetime.fromisoformat(
                            k[2:] + "T" + x.replace("24:", "00:") + ":00+08:00"
                        ).timestamp()

                    add(
                        51,
                        ts(a),
                        ts(b) + (86400 if b <= a or b == "24:00" else 0),
                        html.unescape(t).strip("☆ "),
                    )
    return rows


def retrieve(k):
    url = urls[k]
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        fn = Path(tmp) / "response"
        subprocess.run(
            [
                "/usr/bin/curl",
                "-q",
                "--proto",
                "=https",
                "-fsSL",
                "--max-time",
                "80",
                "--connect-timeout",
                "12",
                "--retry",
                "1",
                "--max-filesize",
                "80000000",
                "-o",
                str(fn),
                url,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return extract(k, fn)


def refresh():
    def get(k):
        p = CACHE / (k + ".json")
        try:
            rows = retrieve(k)
            if not rows:
                raise ValueError("no events")
            if p.exists():
                old = json.loads(p.read_text())
                for i, events in old.items():
                    if int(i) not in rows and any(e[1] > time.time() for e in events):
                        rows[int(i)] = events
            save(p, json.dumps(rows, ensure_ascii=False).encode())
            return True
        except Exception as e:
            print("未刷新", k, type(e).__name__, flush=True)
            return False

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        ok = sum(pool.map(get, urls))
    for p in CACHE.glob("*.json"):
        if p.stem not in urls and p.stem.startswith(("EL20", "SH20")):
            p.unlink()
    print("已刷新", ok, "/", len(urls), flush=True)
    return ok


if __name__ == "__main__":
    refresh()
