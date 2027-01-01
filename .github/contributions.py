import html
import json
import os
import re
from pathlib import Path
from urllib.request import urlopen

summaries = {
    "globaleaks/globaleaks-whistleblowing-software/4852": (
        "GlobaLeaks", "Updated the file uploader to show time remaining in seconds, minutes, or hours, depending on the length of the upload."
    ),
    "seeditsolution/pythonprogram/303": ("pythonprogram", "Added a calculator in Python."),
    "seeditsolution/pythonprogram/251": ("pythonprogram", "Added a Python program that converts Celsius to Fahrenheit."),
}

owner_login = os.getenv("GITHUB_REPOSITORY_OWNER", "sumitchannawar")
query = f"is:pr+is:merged+is:public+author:{owner_login}+-user:{owner_login}"
with urlopen(f"https://api.github.com/search/issues?q={query}&sort=updated&per_page=100", timeout=30) as response:
    results = json.load(response)
if results["incomplete_results"] or not results["items"]:
    raise RuntimeError("Missing or incomplete GitHub results")

entries = []
for pr in sorted(results["items"], key=lambda p: p["pull_request"]["merged_at"], reverse=True)[:5]:
    url = pr["html_url"]
    owner, repo, _, number = url.removeprefix("https://github.com/").split("/")
    title = re.sub(r"([^\w\s])", r"\\\1", html.escape(pr["title"]))
    name, summary = summaries.get(f"{owner}/{repo}/{number}", (repo, title))
    entries.append(f"- [**{name} · #{number}**]({url}) — {summary}")

readme = Path("README.md")
start, end = "<!-- contributions:start -->", "<!-- contributions:end -->"
before, rest = readme.read_text().split(start)
_, after = rest.split(end)
readme.write_text(before + start + "\n" + "\n".join(entries) + "\n" + end + after)
