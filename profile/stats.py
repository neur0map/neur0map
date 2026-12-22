"""Draw profile/numbers.svg with today's Ryoku numbers. Standard library only.

A number that can't be fetched keeps its last value from data.json."""
import base64, html, json, os, re, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
REPO = "https://api.github.com/repos/Ryoku-dev/ryoku"
RELEASE = "https://repo.ryoku.dev/stable/x86_64/release.json"


def fetch(url):
    headers = {"User-Agent": "profile-numbers"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r), r.headers.get("Link", "")


def pages(link):
    """How many items a one-per-page list has, read from its last page link."""
    return int(re.search(r'[?&]page=(\d+)[^>]*>; rel="last"', link)[1])


def update(data, get=fetch):
    jobs = {
        "stars": lambda: get(REPO)[0]["stargazers_count"],
        "contributors": lambda: pages(get(REPO + "/contributors?per_page=1")[1]),
        "commits": lambda: pages(get(REPO + "/commits?per_page=1")[1]),
        "release": lambda: get(RELEASE)[0]["release"],
        "name": lambda: get(RELEASE)[0]["name"],
    }
    new = dict(data)
    for key, job in jobs.items():
        try:
            new[key] = job() or data[key]
        except Exception as e:
            print(f"{key}: kept {data[key]} ({e})")
    return new


def draw(d):
    items = [(f"{d['stars']:,}", "GitHub stars"), (f"{d['contributors']:,}", "contributors"),
             (f"{d['commits']:,}", "commits"), (d["release"], d["name"])]
    width = lambda s: sum(ADVANCE.get(c, .75) for c in s)
    size = min(52, 185 / max(width(a) for a, _ in items))
    label = html.escape("Ryoku: " + ", ".join(f"{a} {b}" for a, b in items))
    font = lambda n: base64.b64encode((HERE / "fonts" / n).read_bytes()).decode()
    body = "".join(
        f'<g class="r" style="animation-delay:{i * .12:.2f}s"><text class="n" x="{115 + i * 220}" y="80" font-size="{size:.1f}">{html.escape(a)}</text>'
        f'<text class="l" x="{115 + i * 220}" y="112">{html.escape(b)}</text></g>' for i, (a, b) in enumerate(items))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 150" width="890" height="150" role="img" aria-label="{label}"><title>{label}</title><style>
@font-face{{font-family:n;src:url(data:font/woff2;base64,{font("numbers.woff2")}) format("woff2")}}
@font-face{{font-family:l;src:url(data:font/woff2;base64,{font("labels.woff2")}) format("woff2")}}
text{{text-anchor:middle}}.n{{font-family:n,sans-serif;fill:#fff}}.l{{font-family:l,sans-serif;font-size:18px;fill:#d5e2f2}}
@keyframes r{{from{{opacity:0;transform:translateY(14px)}}}}.r{{animation:r .8s cubic-bezier(.2,.7,.2,1) both}}
@media(prefers-reduced-motion:reduce){{.r{{animation:none}}}}
</style><rect width="890" height="150" fill="#0b2747"/>{body}</svg>
"""


# glyph widths of numbers.woff2, in ems
ADVANCE = {",": 0.381, "-": 0.416, ".": 0.381, "0": 0.811, "1": 0.731, "2": 0.809, "3": 0.813, "4": 0.819, "5": 0.813, "6": 0.815, "7": 0.755, "8": 0.828, "9": 0.815, "v": 0.75}

if __name__ == "__main__":
    store = HERE / "data.json"
    data = update(json.loads(store.read_text()))
    store.write_text(json.dumps(data, indent=2) + "\n")
    (HERE / "numbers.svg").write_text(draw(data))
