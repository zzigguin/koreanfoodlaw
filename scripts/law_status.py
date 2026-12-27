#!/usr/bin/env python3
"""Compare the site with a checkout of github.com/legalize-kr/legalize-kr.

Usage: law_status.py PATH_TO_LEGALIZE_KR
Prints pages whose law has a newer version, then ministry laws with no page yet.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
key = lambda s: re.sub(r"[\sㆍ·・,]", "", s)


def front(path):
    t = path.read_text(encoding="utf-8").split("\n---", 1)[0]
    f = dict(re.findall(r"^([^\s:-][^:\n]*): *'?\"?(.*?)'?\"?$", t, re.M))
    f["ministries"] = re.findall(r"^- (.+)$", t, re.M)
    return f


laws = {}
for p in pathlib.Path(sys.argv[1], "kr").glob("*/*.md"):
    f = front(p)
    if f.get("법령구분") == "법률":
        laws[key(f["제목"])] = (f, p)
pages = {key(front(p)["law_ko"]): front(p) for p in (ROOT / "_posts").glob("*.html")}

print("## Newer version available")
for k, pg in sorted(pages.items()):
    if k not in laws:
        print("not found in mirror:", pg["law_ko"])
        continue
    f, p = laws[k]
    if f["공포번호"] != pg["act_no"]:
        print(f"{pg['law_ko']} | page: No. {pg['act_no']} ({pg['effective']}) | mirror: No. {f['공포번호']} ({f['시행일자']}, {f.get('상태')}) | {p}")
print("\n## No page yet")
for k, (f, p) in sorted(laws.items()):
    if k not in pages and "농림축산식품부" in f["ministries"] and "원산지" not in k:
        print(f"{f['제목']} | No. {f['공포번호']} ({f['시행일자']}, {f.get('상태')}) | {p}")
