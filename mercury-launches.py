"""Mercury retrograde and launches. Method: mercury-launches-plan.txt. Standard Python, nothing to install.

  python3 mercury-launches.py           reads the two CSV files beside this script and prints the results
  python3 mercury-launches.py --pull    fetches the posts again from the public Hacker News Search API first
"""
import csv, datetime as dt, json, math, re, statistics, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BY_DAY = HERE / "mercury-show-hn-by-day.csv"
LAUNCH = HERE / "mercury-launch-hn-posts.csv"
FIRST, LAST = dt.date(2013, 1, 1), dt.date(2026, 11, 30)
API = "https://hn.algolia.com/api/v1/search_by_date"
# Mercury retrograde, start and end of each, UTC. Worked out by chiefofstars.com's own engine, whose positions
# agree with the Swiss Ephemeris to within 20 arcseconds and retrograde turns to within 14 minutes.
PERIODS = """
2012-03-12T07:50 2012-04-04T10:09
2012-07-15T02:09 2012-08-08T05:44
2012-11-06T23:01 2012-11-26T22:47
2013-02-23T09:38 2013-03-17T20:03
2013-06-26T13:11 2013-07-20T18:17
2013-10-21T10:29 2013-11-10T21:09
2014-02-06T21:41 2014-02-28T14:02
2014-06-07T11:54 2014-07-01T12:51
2014-10-04T17:03 2014-10-25T19:17
2015-01-21T15:54 2015-02-11T14:57
2015-05-19T01:49 2015-06-11T22:32
2015-09-17T18:07 2015-10-09T15:01
2016-01-05T13:08 2016-01-25T21:49
2016-04-28T17:24 2016-05-22T13:18
2016-08-30T13:02 2016-09-22T05:32
2016-12-19T10:55 2017-01-08T09:43
2017-04-09T23:09 2017-05-03T16:33
2017-08-13T01:04 2017-09-05T11:24
2017-12-03T07:31 2017-12-23T01:53
2018-03-23T00:21 2018-04-15T09:18
2018-07-26T04:58 2018-08-19T04:21
2018-11-17T01:29 2018-12-06T21:23
2019-03-05T18:19 2019-03-28T13:59
2019-07-07T23:09 2019-08-01T04:02
2019-10-31T15:40 2019-11-20T19:10
2020-02-17T00:52 2020-03-10T03:51
2020-06-18T05:08 2020-07-12T08:20
2020-10-14T01:06 2020-11-03T17:48
2021-01-30T15:51 2021-02-21T00:55
2021-05-29T22:27 2021-06-22T22:08
2021-09-27T05:09 2021-10-18T15:18
2022-01-14T11:42 2022-02-04T04:11
2022-05-10T11:54 2022-06-03T07:53
2022-09-10T03:35 2022-10-02T09:11
2022-12-29T09:31 2023-01-18T13:09
2023-04-21T08:30 2023-05-15T03:19
2023-08-23T20:00 2023-09-15T20:19
2023-12-13T07:06 2024-01-02T03:08
2024-04-01T22:13 2024-04-25T12:51
2024-08-05T04:59 2024-08-28T21:08
2024-11-26T02:38 2024-12-15T20:59
2025-03-15T06:48 2025-04-07T11:05
2025-07-18T04:38 2025-08-11T07:32
2025-11-09T18:59 2025-11-29T17:39
2026-02-26T06:47 2026-03-20T19:34
2026-06-29T17:37 2026-07-23T22:56
2026-10-24T07:14 2026-11-13T15:52
""".split()


def stamp(text):
    return dt.datetime.fromisoformat(text).replace(tzinfo=dt.timezone.utc).timestamp()


SPANS = [(stamp(a), stamp(b)) for a, b in zip(PERIODS[::2], PERIODS[1::2])]


def retrograde(day):
    noon = dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc).timestamp()
    return int(any(a <= noon < b for a, b in SPANS))


def day_of(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.timezone.utc).date()


def get(tag, a, b):
    query = urllib.parse.urlencode({
        "tags": tag, "hitsPerPage": 1000, "attributesToHighlight": "[]",
        "attributesToRetrieve": "created_at_i,points,num_comments,title",
        "numericFilters": f"created_at_i>={a},created_at_i<{b}",
    })
    for attempt in range(6):
        try:
            request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": "research-script"})
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except Exception:
            if attempt == 5:
                raise
            time.sleep(3 * (attempt + 1))


def window(tag, a, b):
    """Every post in [a, b), splitting the window until the API can return all of it."""
    answer = get(tag, a, b)
    hits = answer["hits"]
    if len(hits) >= 1000 or answer["nbHits"] > len(hits):
        if b - a <= 60:
            raise RuntimeError(f"too many posts in one minute at {a}")
        middle = (a + b) // 2
        return window(tag, a, middle) + window(tag, middle, b)
    return [[int(h["objectID"]), h["created_at_i"], h.get("points") or 0, h.get("num_comments") or 0, int(bool(re.search(r"\bYC\b", h.get("title") or "")))] for h in hits]


def pull(tag, days):
    start, end = int(stamp(FIRST.isoformat())), int(stamp((LAST + dt.timedelta(1)).isoformat()))
    edges = list(range(start, end, days * 86400)) + [end]
    with ThreadPoolExecutor(4) as pool:
        parts = list(pool.map(lambda ab: window(tag, *ab), zip(edges, edges[1:])))
    return sorted({row[0]: row for part in parts for row in part}.values())


def write(show, launch):
    days = [FIRST + dt.timedelta(n) for n in range((LAST - FIRST).days + 1)]
    count = {d: [0, 0, 0] for d in days}
    for row in show:
        seconds, points = row[1], row[2]
        c = count[day_of(seconds)]
        c[0] += 1
        c[1] += points >= 10
        c[2] += points >= 50
    with BY_DAY.open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["date", "retrograde", "show_hn_posts", "with_10_points", "with_50_points"])
        out.writerows([d, retrograde(d), *count[d]] for d in days)
    with LAUNCH.open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["item_id", "date", "retrograde", "points", "yc_in_title"])
        out.writerows([item, day_of(s), retrograde(day_of(s)), p, yc] for item, s, p, _, yc in launch)


def read():
    with BY_DAY.open() as f:
        days = [(dt.date.fromisoformat(r["date"]), int(r["retrograde"]), int(r["show_hn_posts"]), int(r["with_10_points"]), int(r["with_50_points"])) for r in csv.DictReader(f)]
    with LAUNCH.open() as f:
        launch = [((dt.date.fromisoformat(r["date"]) - FIRST).days, int(r["points"]), int(r["yc_in_title"])) for r in csv.DictReader(f)]
    return days, launch


def analyse():
    days, launch = read()
    n = len(days)
    flags = [d[1] for d in days]
    years = [d[0].year for d in days]
    spans = {y: [i for i in range(n) if years[i] == y] for y in sorted(set(years))}
    posts_on, yc_on = {}, {}
    for index, points, yc in launch:
        posts_on.setdefault(index, []).append(points)
        if yc:
            yc_on.setdefault(index, []).append(points)

    def share(column, cal):
        total = weight = 0.0
        for idx in spans.values():
            a_hit = a_all = b_hit = b_all = 0
            for i in idx:
                if cal[i]:
                    a_hit += days[i][column]; a_all += days[i][2]
                else:
                    b_hit += days[i][column]; b_all += days[i][2]
            if a_all and b_all:
                total += a_all * (a_hit / a_all - b_hit / b_all); weight += a_all
        return 100 * total / weight

    def per_day(cal):
        total = weight = 0.0
        for idx in spans.values():
            a = [days[i][2] for i in idx if cal[i]]
            b = [days[i][2] for i in idx if not cal[i]]
            if a and b:
                total += len(a) * (sum(a) / len(a) - sum(b) / len(b)); weight += len(a)
        return total / weight

    def median(cal, on=posts_on):
        total = weight = 0.0
        for idx in spans.values():
            a = [p for i in idx if cal[i] for p in on.get(i, ())]
            b = [p for i in idx if not cal[i] for p in on.get(i, ())]
            if a and b:
                total += len(a) * (statistics.median(a) - statistics.median(b)); weight += len(a)
        return total / weight

    def pooled(column, wanted):
        hit = sum(d[column] for d in days if d[1] == wanted)
        return 100 * hit / sum(d[2] for d in days if d[1] == wanted)

    def check(statistic):
        seen = statistic(flags)
        fake = sorted(statistic(flags[-k:] + flags[:-k]) for k in range(30, n - 29))
        size = sorted(abs(x) for x in fake)
        return {"difference": round(seen, 3), "p": round(sum(x >= abs(seen) for x in size) / len(size), 3),
                "luck_range": round(size[int(0.95 * len(size))], 3), "fake_calendars": len(size),
                "fake_average": round(sum(fake) / len(fake), 3)}

    months = {}
    for i, d in enumerate(days):
        months.setdefault((d[0].year, d[0].month), []).append(i)

    def post_by_post(column, groups):
        """Not in the plan: treats every post as independent (Mantel-Haenszel). Returns the gap and its p value."""
        top = spread = total = weight = 0.0
        for idx in groups.values():
            n1 = sum(days[i][2] for i in idx if flags[i]); h1 = sum(days[i][column] for i in idx if flags[i])
            n0 = sum(days[i][2] for i in idx if not flags[i]); h0 = sum(days[i][column] for i in idx if not flags[i])
            if not (n0 and n1):
                continue
            posts, hits = n0 + n1, h0 + h1
            total += n1 * (h1 / n1 - h0 / n0); weight += n1
            top += h1 - n1 * hits / posts
            spread += n1 * n0 * hits * (posts - hits) / (posts * posts * (posts - 1))
        return {"difference": round(100 * total / weight, 3), "p": round(math.erfc(abs(top) / math.sqrt(2 * spread)), 4)}

    def quarter(year, q):
        chosen = [d for d in days if d[0].year == year and (d[0].month - 1) // 3 == q]
        return round(100 * sum(d[4] for d in chosen) / sum(d[2] for d in chosen), 1)

    retro_days = sum(flags)
    result = {
        "days": n, "retrograde_days": retro_days,
        "periods": sum(1 for i in range(n) if flags[i] and (i == 0 or not flags[i - 1])),
        "show_posts": sum(d[2] for d in days), "show_posts_retrograde": sum(d[2] for d in days if d[1]),
        "launch_posts": len(launch), "launch_posts_retrograde": sum(flags[i] for i, _, _ in launch),
        "launch_posts_yc": sum(yc for _, _, yc in launch),
        "reach50": {"during": round(pooled(4, 1), 3), "other": round(pooled(4, 0), 3), **check(lambda c: share(4, c))},
        # Not in the plan, shown beside the result.
        "simple_test_by_year": post_by_post(4, spans), "simple_test_by_month": post_by_post(4, months),
        "share_2025_by_quarter": [quarter(2025, q) for q in range(4)],
        "reach10": {"during": round(pooled(3, 1), 3), "other": round(pooled(3, 0), 3), **check(lambda c: share(3, c))},
        "per_day": {"during": round(sum(d[2] for d in days if d[1]) / retro_days, 2),
                    "other": round(sum(d[2] for d in days if not d[1]) / (n - retro_days), 2), **check(per_day)},
        "launch_median": {"during": statistics.median(p for i, p, _ in launch if flags[i]),
                          "other": statistics.median(p for i, p, _ in launch if not flags[i]), **check(median)},
        # Not in the plan: the same measure on the posts whose title names YC.
        "launch_median_yc": check(lambda c: median(c, yc_on)),
    }
    # Added after the result: how often a real gap of this size (in points) would pass the bar on the main
    # measure, taking it to add to the luck seen in the fake calendars.
    fake = [share(4, flags[-k:] + flags[:-k]) for k in range(30, n - 29)]
    bar = sorted(map(abs, fake))[int(0.95 * len(fake))]
    result["chance_of_passing"] = {str(gap): round(100 * sum(abs(x - gap) >= bar for x in fake) / len(fake)) for gap in (0.45, 0.7)}
    return result


if __name__ == "__main__":
    if "--pull" in sys.argv:
        write(pull("show_hn", 7), pull("launch_hn", 90))  # pulled fresh, so points may have moved
    print(json.dumps(analyse(), indent=1))
