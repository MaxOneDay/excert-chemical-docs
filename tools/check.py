"""Offline checks for the EXCERT dataset, generated files and links. No network."""
from __future__ import annotations

import csv
from io import StringIO
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, parse_qs

from build import ROOT, C, D, N, P, S, T, build


def check(ok, what):
    if not ok:
        raise ValueError(what)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def unique(pairs):
    obj=dict(pairs)
    check(len(pairs)==len(obj),"Duplicate JSON keys")
    return obj


for path in (ROOT/"data").glob("*.json"):
    json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=unique)
for file, data in build().items():
    check((ROOT/file).is_file() and (ROOT/file).read_bytes()==data.encode("utf-8"),"Stale file "+file)
check([v["number"] for v in N]==list(range(1,17)),"Section order")
check(len({v["url"] for v in T.values()})==len(T),"Duplicate targets")
used, seen, served=set(),set(),set()
for k,v in S.items():
    u=urlsplit(v["url"])
    check(u.scheme=="https" and u.hostname and not u.username and not u.password,k)
    check(v["title"] and v["publisher"] and v["locator"], k)
for k,v in T.items():
    u=urlsplit(v["url"])
    check(u.netloc=="excert-pro.ru" and u.scheme=="https" and u.path.endswith("/") and not u.query and not u.fragment, k)
for group,folder in [(C,"cases"),(D,"documents")]:
    for k,row in group.items():
        check(re.fullmatch("[a-z][a-z0-9-]*",k),k)
        check(row["service"] in T and row["stop"] and row["market"] and row["question"].endswith("?"),k)
        check(row["refs"] and set(row["refs"])<=S.keys(),k)
        check(len(set(row["refs"]))==len(row["refs"]),k)
        used.update(row["refs"])
        body=read(f"{folder}/{k}.md")
        check(row["answer"] in body and row["stop"] in body and T[row["service"]]["url"] in body,k)
        if group is C:
            check(row["brief"] and row["alternative"] and len(row["steps"])>=2,k)
            for step in row["steps"]:
                check(step["document"] in D and step["text"],k)
                seen.add(step["document"])
        else:
            check(row["aliases"] and row["example"] and len(row["inputs"])>=2 and row["check"],k)
check(seen==D.keys(),"Unused documents")
check(used==S.keys(),"Unused or missing references")
check(len({r["question"] for r in C.values()})==len(C),"Duplicate cases")
check(len(list(csv.DictReader(StringIO(read('data/index.csv')))))==len(C)+len(D),'CSV rows')
check(len(list(csv.DictReader(StringIO(read('templates/review.csv')))))==16,'Review sheet')
internal=outside=tracked=0
files=list(ROOT.glob('*.md'))+list(ROOT.glob('*/*.md'))+[ROOT/'llms.txt']
for path in files:
    text=path.read_text(encoding="utf-8")
    for link in re.findall(r'\]\(([^)\n]+)\)',text):
        u=urlsplit(link)
        if not u.scheme:
            target=(path.parent/u.path).resolve()
            check(ROOT in target.parents and target.is_file(), f"{path.name} -> {link}")
            if u.fragment:
                headings=re.findall(r"^#+\s+(.+)$",target.read_text(encoding="utf-8"),re.M)
                check(u.fragment in [re.sub(r"[^\w -]","",v.lower()).replace(" ","-") for v in headings],link)
            internal+=1
            continue
        check(u.scheme=="https" and u.netloc and not u.username and not u.password,link)
        outside+=1
        if u.netloc=="excert-pro.ru":
            if u.path=='/' and not u.query:
                continue
            ids=[k for k,v in T.items() if urlsplit(v['url']).path==u.path]
            check(len(ids)==1, link)
            served.update(ids)
            if path.name=="llms.txt":
                continue
            q=parse_qs(u.query)
            check(set(q)=={"utm_source","utm_medium","utm_campaign","utm_content"},link)
            check(q["utm_source"]==[P["channel"]] and q["utm_medium"]==["referral"] and q["utm_campaign"]==["chemical_docs"],link)
            check(len(q["utm_content"])==1 and re.fullmatch("[a-z0-9-]+",q["utm_content"][0]),link)
            tracked+=1
check(served==T.keys(),"Unlinked services "+str(T.keys()-served))
html=read('guide.html')
match=re.search(r'<script type="application/json" id="data">(.*?)</script>',html,re.S)
check(match and json.loads(match[1])==dict(p=P,c=C,d=D,s=S,n=N,t=T),'Reader data mismatch')
script=html.split('<script>')[-1].split('</script>')[0]
check(not re.search(r"\b(fetch|sendBeacon|localStorage|XMLHttpRequest|WebSocket|eval)\b",script),'Unexpected I/O')
check("default-src 'none'" in html and "form-action 'none'" in html,'Content security policy')
print(f"OK: {len(C)} cases, {len(D)} documents, {len(N)} sections, {len(S)} references, {len(T)} destinations")
print(f"Links: {internal} internal, {outside} external, {tracked} attributed. Offline, no HTTP requests.")
