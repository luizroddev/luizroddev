"""Draws the pictures and fills in data/README.md.tpl. With --refresh, asks GitHub for new numbers first."""
import datetime
import json
import os
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

import world
from icons import ICONS, READY, icon
from palette import DARK, LIGHT
from pixel import svg
from sea import freight
from titles import CARD, card, columns, heading, stars, word, words

ROOT = Path(__file__).resolve().parent.parent
LOGIN = "luizroddev"
BIG, BIG_MERGED = 4, 3  # how many get a line of their own; the ones after them become cards
KNOWN = 100  # stars a repository needs for a pull request merged there to be listed
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
QUERY = """query($login:String!,$merged:String!){
  user(login:$login){contributionsCollection{restrictedContributionsCount contributionCalendar{
    totalContributions weeks{contributionDays{weekday contributionCount}}}}}
  search(query:$merged,type:ISSUE,first:100){nodes{... on PullRequest{title url repository{nameWithOwner stargazerCount}}}}
}"""


def refresh():
    merged = f"author:{LOGIN} type:pr is:merged is:public -user:{LOGIN} sort:created-desc"
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN, "merged": merged}}).encode()
    headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"}
    request = urllib.request.Request("https://api.github.com/graphql", body, headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        sys.exit(f"GitHub refused the query: {answer['errors']}")
    counts = answer["data"]["user"]["contributionsCollection"]
    weeks = [w["contributionDays"] for w in counts["contributionCalendar"]["weeks"]]
    by_day = [sum(d["contributionCount"] for w in weeks for d in w if d["weekday"] == k) for k in range(7)]
    pulls = [n for n in answer["data"]["search"]["nodes"] if n and n["repository"]["stargazerCount"] >= KNOWN]
    pulls.sort(key=lambda n: -n["repository"]["stargazerCount"])
    return {
        "total": counts["contributionCalendar"]["totalContributions"],
        "private": counts["restrictedContributionsCount"],
        "busiest_day": DAYS[by_day.index(max(by_day))],
        "weeks": [sum(d["contributionCount"] for d in w) for w in weeks],
        "merged": [{"repo": n["repository"]["nameWithOwner"], "stars": n["repository"]["stargazerCount"],
                    "title": n["title"], "url": n["url"]} for n in pulls],
    }


def picture(name, draw, alt, size='width="840"'):
    for theme_name, theme in (("dark", DARK), ("light", LIGHT)):
        (ROOT / f"assets/{name}-{theme_name}.svg").write_text(svg(*draw(theme, escape(alt))), "utf-8", newline="\n")
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
        f'<img alt="{escape(alt, quote=True)}" src="./assets/{name}-light.svg" {size}></picture>'
    )


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def plain(title):
    """Keeps a List<String> from being read as HTML. Between backticks it is safe already."""
    return re.sub("`[^`]+`|<", lambda m: "&lt;" if m[0] == "<" else m[0], title)


def link(url, inside):
    return f'<a href="{escape(url, quote=True)}">{inside}</a>'


def lettering(name, title):
    out, start = "", 0
    for n, text in enumerate(words(title), 1):
        wide = len(columns(text))
        out += picture(f"title-{name}-{n}", lambda t, alt: word(t, text, start, alt), text, f'width="{wide * 3}"')
        start += wide
    return out


def sign(file, text):
    wide = heading(DARK, text, "")[2] * 3
    return picture(file, lambda t, alt: heading(t, text, alt), text, f'width="{wide}"')


def line(file, draw, name, title, url, about, after=""):
    """A picture on the left, the name in large letters and a text that can be selected and clicked."""
    left = picture(file, draw, "", 'align="left" width="72"')
    return f'{link(url, left + lettering(name, title) + after)}<br>\n{about}\n<br clear="left">'


def cards(entries):
    """entries: file name, how to draw the 24 x 24 picture, title, address and what a screen reader says."""
    return "\n".join(
        link(url, picture(f"card-{name}", lambda t, alt: card(t, draw(t, ""), title, alt), alt, f'width="{CARD * 3}"'))
        for name, draw, title, url, alt in entries)


def merged(pulls):
    """One boat per repository, the most starred first, with one crate per pull request."""
    repos = {}
    for pull in pulls:
        repos.setdefault(pull["repo"], []).append(pull)
    if not repos:
        return ""
    out, small = [sign("merged", "Merged upstream")], []
    for repo, mine in repos.items():
        name, title = slug(repo), repo.split("/")[1]
        everything = f"https://github.com/{repo}/pulls?q=is%3Apr+is%3Amerged+author%3A{LOGIN}"
        boat = lambda t, alt, crates=len(mine): freight(t, crates, alt)
        if len(out) <= BIG_MERGED:
            about = [f"[{plain(p['title'])}]({p['url']})" for p in mine[:2]]
            if mine[2:]:
                about[-1] += f" [and {len(mine) - 2} more]({everything})"
            count = mine[0]["stars"]
            wide = stars(DARK, count, "")[2] * 3
            fame = picture(f"stars-{name}", lambda t, alt: stars(t, count, alt), f" ({count:,} stars)", f'width="{wide}"')
            out.append(line(f"boat-{name}", boat, name, title, everything, "<br>\n".join(about), fame))
        else:
            small.append((name, boat, title, everything, f"{repo}: {len(mine)} merged"))
    if small:
        out.append(cards(small[:6]))
    out.append("<sub>One crate for each pull request they merged.</sub>")
    out.append(sign("mine", "My own"))
    return "\n\n".join(out) + "\n\n"


def projects(entries):
    out, small = [], []
    for p in entries:
        name, tile = slug(p["title"]), p.get("icon", "chest")
        if tile not in ICONS | READY:
            sys.exit(f"data/profile.json: there is no icon called {tile}. There are {', '.join(ICONS | READY)}.")
        draw = lambda t, alt, tile=tile: icon(t, tile, alt)
        if len(out) < BIG:
            out.append(line(f"icon-{tile}", draw, name, p["title"], p["url"], p["about"]))
        else:
            small.append((name, draw, p["title"], p["url"], f"{p['title']}: {p['about']}"))
    return "\n\n".join(out + ([cards(small)] if small else []))


def main():
    stats_file = ROOT / "data/stats.json"
    if "--refresh" in sys.argv:
        stats_file.write_text(json.dumps(refresh(), ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
    stats = json.loads(stats_file.read_text("utf-8"))
    profile = json.loads((ROOT / "data/profile.json").read_text("utf-8"))
    (ROOT / "assets").mkdir(exist_ok=True)
    for old in (ROOT / "assets").glob("*.svg"):
        old.unlink()

    today = datetime.date.today()
    level, progress = today.year - 2012, today.timetuple().tm_yday / 366
    values = {
        "sea": picture("sea", lambda t, alt: world.opening(t, profile["chat"], alt),
                       "A dolphin swims under a small boat. " + " ".join(profile["chat"])),
        "status": picture("status", lambda t, alt: world.status(t, level, progress, alt),
                          f"Ten hearts and an experience bar at level {level}: one level per year since 2012."),
        "year": picture("year", lambda t, alt: world.year(t, stats["weeks"], alt),
                        f"My contributions over the last year as islands made of blocks, "
                        f"one column per week. The highest week has {max(stats['weeks']):,}."),
        "merged": merged(stats["merged"]),
        "projects": projects(profile["projects"]),
        "icons": ", ".join(ICONS | READY),
        "block": str(world.block_size(stats["weeks"])),
        "private": f"{stats['private'] / max(stats['total'], 1):.0%}",
        "busiest_day": stats["busiest_day"],
    }
    text = (ROOT / "data/README.md.tpl").read_text("utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    (ROOT / "README.md").write_text(text, "utf-8", newline="\n")


if __name__ == "__main__":
    main()
