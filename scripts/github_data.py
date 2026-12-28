"""Fetch public profile statistics and the same calendar shown on GitHub."""

import json
import os
import re
from datetime import date, timedelta
from html.parser import HTMLParser
from urllib.request import Request, urlopen

USER = "Chenxxxxxx06"


def _api(suffix=""):
    req = Request(f"https://api.github.com/users/{USER}{suffix}",
                  headers={"Accept": "application/vnd.github+json"})
    if token := os.getenv("GITHUB_TOKEN"):
        req.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(req, timeout=20) as response:
        return json.load(response)


class _Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_heading = False
        self.heading = ""
        self.days = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id") == "js-contribution-activity-description":
            self.in_heading = True
        if tag == "td" and "data-date" in attrs:
            self.days.append((date.fromisoformat(attrs["data-date"]), int(attrs["data-level"])))

    def handle_data(self, data):
        if self.in_heading:
            self.heading += data

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False

    def result(self):
        match = re.search(r"([0-9,]+)\s+contributions?\b", self.heading)
        self.days.sort()
        if not match or not 365 <= len(self.days) <= 372:
            raise ValueError("Missing GitHub contribution total or calendar")
        start = self.days[0][0]
        for offset, (day, level) in enumerate(self.days):
            if day != start + timedelta(days=offset) or level not in range(5):
                raise ValueError(f"Unexpected GitHub calendar entry: {day}, {level}")
        return int(match[1].replace(",", "")), self.days


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Invalid GitHub count")
    return value


def fetch() -> dict:
    """Return repos, stars, followers, contributions and chronological (date, level) days."""
    user = _api()
    repos = _count(user["public_repos"])
    followers = _count(user["followers"])
    seen = set()
    stars = 0
    for page in range(1, (repos + 99) // 100 + 1):
        for repo in _api(f"/repos?type=owner&per_page=100&page={page}"):
            if repo["private"] or repo["owner"]["id"] != user["id"] or repo["id"] in seen:
                raise ValueError("Unexpected repository in public results")
            seen.add(repo["id"])
            if not repo["fork"]:
                stars += _count(repo["stargazers_count"])
    if len(seen) != repos:
        raise ValueError("Incomplete public repository list")

    calendar = _Calendar()
    url = f"https://github.com/users/{USER}/contributions"
    with urlopen(Request(url, headers={"Accept-Language": "en"}), timeout=20) as response:
        calendar.feed(response.read().decode("utf-8"))
    calendar.close()
    contributions, days = calendar.result()
    return {"repos": repos, "stars": stars, "followers": followers,
            "contributions": contributions, "days": days}
