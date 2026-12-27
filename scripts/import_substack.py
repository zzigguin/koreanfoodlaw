#!/usr/bin/env python3
"""Copy published posts from koreanfoodlaw.substack.com into _posts/.

Existing posts are never overwritten, so it is safe to run again.
Each slug needs a topic in TOPICS; an unknown slug is listed and skipped.
"""
import html, json, pathlib, re, subprocess, sys, time, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://koreanfoodlaw.substack.com/api/v1/"
TOPICS = json.loads((ROOT / "scripts/topics.json").read_text())


def get(path):
    for i in range(4):
        r = subprocess.run(["curl", "-sS", "-m", "20", API + path], capture_output=True, text=True)
        try:
            return json.loads(r.stdout)
        except ValueError:
            time.sleep(3 * (i + 1))
    sys.exit("Could not read " + path)


def slugs():
    seen, cursor = [], ""
    for _ in range(30):
        page = get("archive?sort=new&limit=12" + ("&cursor=" + urllib.parse.quote(cursor) if cursor else ""))
        new = [p["slug"] for p in page["posts"] if p["slug"] not in seen]
        seen += new
        cursor = page.get("nextCursor")
        if not cursor or not new:
            break
    return seen


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def convert(p):
    topic = next((t for k, t in TOPICS.items() if p["slug"].startswith(k)), None)
    if not topic:
        print("NEEDS TOPIC:", p["slug"], "|", p["title"])
        return False
    body = p["body_html"]
    items = [text(x) for x in re.findall(r"<li>(.*?)</li>", body.split("</ul>")[0], re.S)]
    en = re.sub(r"^[^:]+:\s*", "", items[0])
    en = re.sub(r"\s*\([^()]*[가-힣].*$", "", en)
    src = text(re.search(r"<em>Source:(.*?)</em>", body, re.S).group(1))
    m = re.search(r"\(law\.go\.kr\),\s*(.+?)\s*\[Act No\. (\d+), effective (\d{4}-\d\d-\d\d)", src)
    meta = {"title": p["title"], "subtitle": p["subtitle"], "date": p["post_date"], "topic": topic,
            "law_en": en, "law_ko": m.group(1), "act_no": m.group(2), "effective": m.group(3)}
    body = re.sub(r"(</(?:h2|p|ul|ol|div)>)(?=<(?:h2|p|ul|ol|div))", r"\1\n\n", body)
    front = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False) if k not in ('date', 'effective') else v}" for k, v in meta.items())
    out = ROOT / "_posts" / f"{p['post_date'][:10]}-{p['slug']}.html"
    out.write_text(f"---\n{front}\n---\n{body}\n")
    print("added", out.name, "|", en, "|", m.group(1))
    return True


have = {f.stem[11:] for f in (ROOT / "_posts").glob("*.html")}
todo = [s for s in slugs() if s not in have]
if len(sys.argv) > 1:
    posts = [p for p in json.load(open(sys.argv[1])) if p["slug"] in todo]
else:
    posts = [get("posts/" + s) for s in todo]
print(sum(convert(p) for p in posts), "added of", len(todo))
