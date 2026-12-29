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
from icons import icon
from palette import DARK, LIGHT
from pixel import svg
from titles import columns, word, words

ROOT = Path(__file__).resolve().parent.parent
LOGIN = "luizroddev"
BIG = 4  # projects with an icon and a drawn title; the ones after them get a line of text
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
        "merged": [{"repo": n["repository"]["nameWithOwner"], "title": n["title"], "url": n["url"]} for n in pulls],
    }


def picture(name, draw, alt, size='width="840"'):
    for theme_name, theme in (("dark", DARK), ("light", LIGHT)):
        (ROOT / f"assets/{name}-{theme_name}.svg").write_text(svg(*draw(theme, escape(alt))), "utf-8", newline="\n")
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
        f'<img alt="{escape(alt, quote=True)}" src="./assets/{name}-light.svg" {size}></picture>'
    )


def merged(pulls):
    """One line per repository, the most starred first, with the newest pull request and how many more there are."""
    repos = {}
    for pull in pulls:
        repos.setdefault(pull["repo"], []).append(pull)
    lines = []
    for repo, (newest, *others) in list(repos.items())[:6]:
        line = f"- [{escape(newest['title'])}]({newest['url']}) in {repo}"
        if others:
            line += f", [and {len(others)} more](https://github.com/{repo}/pulls?q=is%3Amerged+author%3A{LOGIN})"
        lines.append(line)
    return "Merged in other people's projects:\n\n" + "\n".join(lines) + "\n\n" if lines else ""


def projects(entries):
    out = []
    for p in entries[:BIG]:
        name, start = p.get("icon", "chest"), 0
        slug = re.sub(r"[^a-z0-9]+", "-", p["title"].lower()).strip("-")
        link = picture(f"icon-{name}", lambda t, alt: icon(t, name, alt), "", 'align="left" width="72"')
        for n, text in enumerate(words(p["title"]), 1):
            wide = len(columns(text))
            link += picture(f"title-{slug}-{n}", lambda t, alt: word(t, text, start, alt), text, f'width="{wide * 3}"')
            start += wide
        out.append(f'<a href="{escape(p["url"], quote=True)}">{link}</a><br>\n{p["about"]}\n<br clear="left">')
    if entries[BIG:]:
        out.append("Also mine:\n\n" + "\n".join(f"- [{p['title']}]({p['url']}): {p['about']}" for p in entries[BIG:]))
    return "\n\n".join(out)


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
