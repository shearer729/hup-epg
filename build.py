from sources import *
import io, csv, shutil

D = {
    "阿森纳": "Arsenal",
    "曼联": "Manchester United|Manchester Utd|Man United|Man Utd|Man U",
    "曼城": "Manchester City|Man City",
    "热刺": "Tottenham Hotspur|Tottenham|Spurs",
    "切尔西": "Chelsea",
    "利物浦": "Liverpool",
    "埃弗顿": "Everton",
    "桑德兰": "Sunderland",
    "水晶宫": "Crystal Palace|C. Palace|C Palace",
    "布伦特福德": "Brentford",
    "布莱顿": "Brighton & Hove Albion|Brighton",
    "伯恩茅斯": "Bournemouth",
    "赫尔城": "Hull City|Hull",
    "伊普斯维奇": "Ipswich Town|Ipswich",
    "诺丁汉森林": "Nottingham Forest|Nottm Forest|Nott'm Forest|Nott'm For|Notts Forest",
    "利兹联": "Leeds United|Leeds",
    "纽卡斯尔联": "Newcastle United|Newcastle Utd|Newcastle",
    "富勒姆": "Fulham",
    "阿斯顿维拉": "Aston Villa",
    "考文垂": "Coventry City|Coventry",
    "西汉姆联": "West Ham United|West Ham",
    "莱斯特城": "Leicester City|Leicester",
    "狼队": "Wolverhampton Wanderers|Wolves",
    "巴塞罗那": "FC Barcelona|Barcelona",
    "皇家马德里": "Real Madrid",
    "马德里竞技": "Atlético de Madrid|Atletico Madrid",
    "拜仁慕尼黑": "Bayern Munich|Bayern München|Bayern",
    "多特蒙德": "Borussia Dortmund|Dortmund",
    "尤文图斯": "Juventus",
    "国际米兰": "Inter Milan",
    "AC米兰": "AC Milan",
    "罗马": "AS Roma",
    "那不勒斯": "Napoli",
    "巴黎圣日耳曼": "Paris Saint-Germain|PSG",
    "皇家社会": "Real Sociedad",
    "英超": "Premier League|PL",
    "意甲": "Serie A",
    "西甲": "La Liga|LaLiga",
    "德甲": "Bundesliga",
    "法甲": "Ligue 1",
    "欧冠": "UEFA Champions League",
    "英格兰足总杯": "Emirates FA Cup|FA Cup",
    "常规赛": "Regular Season",
    "精华": "Highlights|Hlts|Hls",
    "直播": "Live",
    "重播": "Replay",
    "半决赛": "Semi-Final",
    "总决赛": "Finals",
    "决赛": "Final",
    "男篮大学联赛": "Men's College Basketball",
    "大学篮球": "College Basketball",
    "体育中心": "SportsCenter|SportsCentre",
    "英超故事": "PL Stories",
    "英超金球": "PL Goals",
    "英超经典": "PL Greatest Games|PL Greatest",
    "英超传奇": "PL Legends",
    "英超回顾": "PL Rewind",
    "一级方程式": "Formula 1",
    "高山滑雪": "Ski alpin",
    "世界杯": "World Cup|Weltcup",
    "网球": "Tennis",
    "高尔夫": "Golf",
    "板球": "Cricket",
    "斯诺克": "Snooker",
    "拳击": "Boxing",
    "冰球": "Ice Hockey",
    "回顾": "Review",
    "赛前": "Pregame|Preshow",
    "赛后": "Postgame|Postshow",
}
for (
    pair
) in "Atlanta Hawks 老鹰|Boston Celtics 凯尔特人|Brooklyn Nets 篮网|Charlotte Hornets 黄蜂|Chicago Bulls 公牛|Cleveland Cavaliers 骑士|Dallas Mavericks 独行侠|Denver Nuggets 掘金|Detroit Pistons 活塞|Golden State Warriors 勇士|Houston Rockets 火箭|Indiana Pacers 步行者|Los Angeles Clippers 快船|LA Clippers 快船|Los Angeles Lakers 湖人|LA Lakers 湖人|Memphis Grizzlies 灰熊|Miami Heat 热火|Milwaukee Bucks 雄鹿|Minnesota Timberwolves 森林狼|New Orleans Pelicans 鹈鹕|New York Knicks 尼克斯|Oklahoma City Thunder 雷霆|Orlando Magic 魔术|Philadelphia 76ers 76人|Phoenix Suns 太阳|Portland Trail Blazers 开拓者|Sacramento Kings 国王|San Antonio Spurs 马刺|Toronto Raptors 猛龙|Utah Jazz 爵士|Washington Wizards 奇才".split(
    "|"
):
    eng, zh = pair.rsplit(" ", 1)
    D[zh] = eng
lookup = {key.lower(): v for v, ks in D.items() for key in ks.split("|")}
pat = re.compile(
    r"(?<![a-zA-Z])("
    + "|".join(re.escape(t) for t in sorted(lookup, key=len, reverse=True))
    + r")(?![a-zA-Z])",
    re.I,
)
clubs = dict(
    zip(
        "BRE NEW MCI HUL BOU COV LEE FUL LIV TOT BHA IPS NFO EVE SUN CRY ARS MUN CHE AVL".split(),
        "布伦特福德 纽卡斯尔联 曼城 赫尔城 伯恩茅斯 考文垂 利兹联 富勒姆 利物浦 热刺 布莱顿 伊普斯维奇 诺丁汉森林 埃弗顿 桑德兰 水晶宫 阿森纳 曼联 切尔西 阿斯顿维拉".split(),
    )
)


def tr(t, i):
    if i in [1, 2, 3, 4, 5, 6, 7, 8, 14, 15, 16, 17, 18, 19, 20, 34, 35]:
        t = re.sub(
            r"\b([A-Z]{3}) [vV]s? ([A-Z]{3})\b",
            lambda m: (
                clubs[m[1]] + " vs " + clubs[m[2]]
                if m[1] in clubs and m[2] in clubs
                else m[0]
            ),
            t,
        )
        t = re.sub(r"\bMW(\d+)\b", r"第\1轮", t)
    t = t.replace("Women's College Basketball", "大学女篮").replace(
        "Men's College Basketball", "大学男篮"
    )
    t = re.sub(r"\s+(?:lwn|vs?\.?)\s+", " vs ", t, flags=re.I)
    t = pat.sub(lambda m: lookup[m[0].lower()], t)
    return (
        t.replace("(L)", "直播")
        .replace("(D)", "延播")
        .replace("英格兰超级联赛", "英超")
        .strip()
    )


def idle(t):
    return bool(
        re.search(
            r"請留意下場|暂时未有|暫時未有|请留意下场|非賽事直播時段|非赛事直播时段|^Astro Premier League [34]$|stay tuned|no programmes?|no information|^休播|^停播|^TBA$|^TBD$|^To be announced|^Coming Soon",
            t,
            re.I,
        )
    )


def fmt(sec, form="%Y%m%d%H%M%S %z"):
    return dt.datetime.fromtimestamp(sec, TZ).strftime(form)


def load():
    data = defaultdict(list)
    aux = defaultdict(dict)
    src = {}
    sources = {}
    for k, url in urls.items():
        f = CACHE / (k + ".json")
        if not f.exists():
            continue
        s = f.read_text()
        if k in ("HK", "MV", "TW") or k.startswith("EL"):
            if shutil.which("uconv"):
                s = subprocess.check_output(
                    ["uconv", "-x", "Traditional-Simplified"], input=s.encode()
                ).decode()
        for key, ev in json.loads(s).items():
            i = int(key)
            if k == "HK1":
                aux[i].update({(a, b): (t, sub) for a, b, t, sub in ev})
                continue
            data[i] += ev
            src[i] = k[:2] if k.startswith(("EL", "SH")) else k
            sources.setdefault(i, url)
    for i, d in aux.items():
        if not any(e[1] > time.time() for e in data[i]):
            data[i] = [[a, b, t, s] for (a, b), (t, s) in d.items()]
            src[i] = "HK1"
            sources[i] = urls["HK1"]
    return data, aux, src, sources


regions = {
    "HK": "香港",
    "HK1": "香港",
    "MV": "台湾 MyVideo",
    "TW": "台湾",
    "EL": "台湾 ELTA",
    "ST": "马来西亚 Astro",
    "MY": "马来西亚",
    "UK1": "英国",
    "CN": "大陆",
    "GD": "广东",
    "SH": "上海",
    "CA": "加拿大",
    "JP": "日本",
    "US": "美国",
    "DE": "德国",
    "PH": "菲律宾",
    "PE1": "秘鲁",
    "BR": "巴西",
    "PLEX1": "Plex 英语版",
    "PEACOCK1": "美国 Peacock",
    "IN1": "印度",
}
notes = {
    46: "缺少有线 18 台节目表，未套用 myTV 18 台",
    48: "无法确认 88 跑马台的播出平台",
    63: "未确认具体台号，未套用 TVB Plus 或 SUPER Sports",
    23: "NowNBA 暂按 641 台",
    24: "NBA 简称暂按 NBA TV",
    26: "Now 体育简称暂按 630 台",
    44: "NBC GOLF 暂按美国 Golf Channel",
    118: "cricbuss 暂按 CricBuzz",
    9: "MUTV_MATCH 暂按香港曼联电视",
}


def previous():
    # Use a still-valid listing only when the new fetch for that station failed.
    prev = ROOT / "hup.xml"
    old = defaultdict(list)
    if prev.is_file():
        first = {ns[0]: i for i, (name, ns) in enumerate(channels[1:], 1)}
        for e in ET.parse(prev).getroot().iterfind("programme"):
            i = first.get(e.get("channel"))
            if i:
                old[i].append(
                    (
                        stamp(e.get("start"), False),
                        stamp(e.get("stop"), False),
                        e.findtext("title"),
                        e.findtext("desc") or e.findtext("title"),
                    )
                )
    return old


def build():
    data, aux, src, sources = load()
    now = int(time.time())
    out = ET.Element("tv", {"generator-info-name": "Hup Sports Guide"})
    report = []
    events = {}
    summary = defaultdict(int)
    prior = previous()
    fresh = 0
    for i, (name, aliases) in enumerate(channels[1:], 1):
        for alias in aliases:
            c = ET.SubElement(out, "channel", id=alias)
            ET.SubElement(c, "display-name").text = alias
        seq = []
        last = 0
        for a, b, t, s in sorted(data[i]):
            if b <= now - 86400 or a < last or a >= b:
                continue
            other = aux[i].get((a, b))
            if other and not idle(t) and re.search(r"\bvs?\.? ", other[1], re.I):
                s = other[1]
            if s and s.lower() not in t.lower() and not idle(t):
                t += " · " + s
            seq.append((a, b, tr(t, i), t))
            last = b
        fallback = False
        if any(e[1] > now for e in seq):
            fresh += 1
        elif any(e[1] > now for e in prior[i]):
            seq = [e for e in prior[i] if e[1] > now - 86400]
            fallback = True
        events[i] = seq
        valid = [e for e in seq if e[1] > now]
        titles = [e for e in valid if not idle(e[3])]
        status = (
            "有节目"
            if titles
            else (
                "仅时段提示"
                if valid
                else "缺节目源" if i in notes and i in (46, 48, 63) else "暂无更新"
            )
        )
        summary[status] += 1
        note = notes.get(i, "")
        if fallback:
            note += " 沿用仍有效的上次节目"
        if i in (
            41,
            44,
            74,
            75,
            76,
            86,
            87,
            94,
            95,
            96,
            98,
            105,
            106,
            107,
            108,
            110,
            111,
            119,
            120,
            121,
        ):
            note += " 版本待核对"
        report.append(
            [
                name,
                status,
                len(titles),
                fmt(valid[-1][1], "%Y-%m-%d %H:%M") if valid else "",
                regions.get(src.get(i), ""),
                "、".join(aliases),
                note.strip(),
                sources.get(i, ""),
            ]
        )
    for i, seq in events.items():
        for alias in channels[i][1]:
            for a, b, t, orig in seq:
                e = ET.SubElement(
                    out, "programme", channel=alias, start=fmt(a), stop=fmt(b)
                )
                ET.SubElement(e, "title").text = t
                if t != orig:
                    ET.SubElement(e, "desc").text = orig
    buf = io.StringIO()
    csv.writer(buf).writerows(
        [
            [
                "频道",
                "状态",
                "当前及后续节目数",
                "时段截至（北京时间）",
                "采用版本",
                "hup 原名",
                "备注",
                "来源",
            ]
        ]
        + report
    )
    xml = (
        ET.tostring(out, encoding="utf-8", xml_declaration=True)
        .replace(b"</programme>", b"</programme>\n")
        .replace(b"</channel>", b"</channel>\n")
    )
    ET.fromstring(xml)
    if summary["有节目"] < 55 or fresh < 65:
        raise ValueError("Too few fresh stations")
    if not all(any(e[1] > now for e in events[i]) for i in (1, 2)):
        raise ValueError("Missing Premier League schedule")
    if re.search(rb"(?i)://|www[.]|[.]m3u8|token=|password=", xml):
        raise ValueError("Unexpected links in programme data")
    if (
        len(channels) != 122
        or len(set(c.get("id") for c in out.findall("channel"))) != 176
    ):
        raise ValueError("Invalid alias map")
    print("Fresh channels:", fresh)
    save(ROOT / "hup.xml", xml)
    save(ROOT / "hup.xml.gz", gzip.compress(xml, compresslevel=5, mtime=0))
    save(ROOT / "coverage.csv", buf.getvalue().encode("utf-8-sig"))
    save(
        ROOT / "status.json",
        json.dumps(
            dict(updated=fmt(now, "%Y-%m-%d %H:%M"), summary=summary, channels=report),
            ensure_ascii=False,
        ).encode(),
    )
    print(fmt(now), dict(summary), len(xml), flush=True)


if __name__ == "__main__":
    build()
