"""Safe public projection and deterministic retrieval for a fictional portfolio."""
import copy
import html
import re
import threading
from urllib.parse import urlsplit

def safe_url(value):
    if not isinstance(value,str):
        raise ValueError("URL must be text")
    parts=urlsplit(value)
    if parts.scheme!="https" or not parts.hostname or parts.username or parts.password or any(ch.isspace() for ch in value):
        raise ValueError("Only ordinary HTTPS document links are accepted")
    return value

def validate(data):
    if not isinstance(data,dict) or not isinstance(data.get("name"),str) or not data["name"].strip():
        raise ValueError("Name required")
    if not isinstance(data.get("entries"),list):
        raise ValueError("Entries required")
    ids=set()
    public=[]
    for item in data["entries"]:
        if not isinstance(item,dict):
            raise ValueError("Invalid entry")
        if item.get("visibility")!="public":
            continue
        keys=("id","title","summary","url","category")
        if any(not isinstance(item.get(k),str) or not item[k].strip() for k in keys):
            raise ValueError("Missing or invalid public fields")
        if item["id"] in ids:
            raise ValueError("Duplicate public ID")
        ids.add(item["id"])
        safe_url(item["url"])
        public.append({k:item[k] for k in keys})
    return {"name":data["name"],"entries":public}

class Snapshot:
    def __init__(self,data):
        self.lock=threading.RLock()
        self._public=validate(data)
    def replace(self,data):
        # All validation precedes the atomic swap. Failed writes preserve last good snapshot.
        validated=validate(data)
        with self.lock:
            self._public=validated
    def read(self):
        with self.lock:
            return copy.deepcopy(self._public)
    def search(self,query,limit=3):
        if not isinstance(query,str) or len(query)>300 or not isinstance(limit,int) or not 1<=limit<=10:
            raise ValueError("Invalid search")
        terms=set(re.findall(r"\w+",query.casefold()))
        found=[]
        for row in self.read()["entries"]:
            words=set(re.findall(r"\w+",(row["title"]+" "+row["summary"]).casefold()))
            score=len(terms & words)
            if score: found.append((score,row))
        found.sort(key=lambda x:(-x[0],x[1]["id"]))
        return {"status":"found" if found else "no_evidence","results":[{"title":r["title"],"excerpt":r["summary"],"source":r["url"]} for _,r in found[:limit]]}
    def render(self):
        data=self.read()
        esc=html.escape
        cards="".join(f'<article><h2><a href="{esc(r["url"],quote=True)}">{esc(r["title"])}</a></h2><p>{esc(r["summary"])}</p><small>{esc(r["category"])}</small></article>' for r in data["entries"])
        return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(data["name"])}</title><style>body{{font:1.05rem/1.6 system-ui;max-width:760px;margin:40px auto;padding:0 18px;color:#24223b;background:#f7f6fa}}article{{background:white;padding:16px 24px;margin:16px 0;border-radius:12px}}a{{color:#5735aa}}</style><main><h1>{esc(data["name"])}</h1><p>Illustrative public portfolio</p>{cards}</main></html>'
