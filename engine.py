"""Persistent conflict-aware memory engine, with semantic AI and temporal rules."""
import sqlite3
import json
import re
import os
from datetime import date

import ai
import networkx as nx

DB = os.getenv("MEMORY_DB", "memory.db")

def norm(s):
    return " ".join(s.lower().split())

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY, entity TEXT, attribute TEXT, value TEXT,
        context TEXT, effective TEXT, until_date TEXT, status TEXT,
        confidence REAL, evidence TEXT, depends TEXT);
        CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY, action TEXT, memory_id INTEGER,
        reason TEXT, related TEXT);""")
    return c

def rows(c):
    return [dict(r) for r in c.execute("SELECT * FROM memories ORDER BY id")]

def parse(text):
    m = re.fullmatch(r"(.+?)\s+(uses|migrated to|upgraded to|runs|is|has)\s+(.+?)[.!]?", text.strip(), re.I)
    if not m:
        raise ValueError("Use structured fields or a sentence such as Server A uses Python 3.10.")
    entity, verb, value = m.groups()
    context = "general"
    cm = re.search(r"\s+(?:in|for)\s+(production|testing|development)$", value, re.I)
    if cm:
        context = cm[1]
        value = value[:cm.start()]
    if re.match(r"Python\s+", value, re.I):
        attribute = "Python version"
        value = re.sub(r"^Python\s+", "", value, flags=re.I)
    else:
        attribute = {"is": "state", "has": "property"}.get(verb.lower(), "software")
    return dict(entity=entity, attribute=attribute, value=value, context=context,
                update=verb.lower() in ("migrated to", "upgraded to"))

def ingest(d):
    for k in ("entity", "attribute", "value", "context", "source"):
        if not str(d.get(k, "")).strip():
            raise ValueError(k + " is required")
    effective = date.fromisoformat(d["effective"]).isoformat()
    reliability = float(d["reliability"])
    if not 0 <= reliability <= 1:
        raise ValueError("Reliability must be 0–1")
    dep = d.get("depends", [])
    evidence = dict(source=d["source"], reliability=reliability,
                    effective=effective, text=d.get("text", ""))
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        allrows = rows(c)
        if any(x not in [r["id"] for r in allrows] for x in dep):
            raise ValueError("Unknown dependency ID")
        related = [r for r in allrows if norm(r["entity"]) == norm(d["entity"])
                   and norm(r["attribute"]) == norm(d["attribute"])]
        if ai.MODE == "ai":
            candidates = [r for r in allrows if norm(r["entity"]) == norm(d["entity"])
                          and r not in related]
            for i, sim in ai.rank(d["attribute"], [r["attribute"] for r in candidates]):
                if sim >= .82:
                    related.append(candidates[i])
        same = [r for r in related if norm(r["context"]) == norm(d["context"])
                and r["status"] == "accepted"]
        covering = next((r for r in reversed(same) if r["effective"] <= effective
                        and (not r["until_date"] or effective < r["until_date"])), None)
        future = sorted([r for r in same if r["effective"] > effective], key=lambda r: r["effective"])
        end = future[0]["effective"] if future else None
        action = "COEXIST" if related else "ADD"
        reason = "Distinct context or first fact"
        status = "accepted"
        nli = {}
        if covering and ai.MODE == "ai":
            nli = ai.compare(
                f"{covering['entity']} {covering['attribute']} is {covering['value']}.",
                f"{d['entity']} {d['attribute']} is {d['value']}.")
            evidence["nli"] = nli
        equivalent = bool(covering and (
            norm(covering["value"]) == norm(d["value"]) or (
                nli.get("entailment", 0) >= .90 and not re.search(r"\d", covering["value"] + d["value"]))))
        if reliability < .25:
            action = "REJECT"
            reason = "Source below minimum trust threshold"
            status = "rejected"
        elif equivalent:
            ev = json.loads(covering["evidence"])
            ev.append(evidence)
            score = max(x["reliability"] for x in ev)
            c.execute("UPDATE memories SET evidence=?,confidence=? WHERE id=?",
                      (json.dumps(ev), score, covering["id"]))
            mid = covering["id"]
            action = "MERGE"
            reason = "Equivalent fact in same validity interval; evidence retained"
            c.execute("INSERT INTO events(action,memory_id,reason,related) VALUES(?,?,?,?)",
                      (action, mid, reason, json.dumps([mid])))
            return dict(action=action, id=mid, reason=reason, nli=nli)
        elif covering:
            if (d.get("update") and reliability >= .7
                    and reliability >= covering["confidence"] - .1
                    and effective > covering["effective"]):
                action = "MODIFY" if d.get("correction") else "REPLACE"
                reason = "Trusted explicit update; previous validity interval closed"
                end = covering["until_date"]
                c.execute("UPDATE memories SET until_date=? WHERE id=?",
                          (effective, covering["id"]))
            else:
                action = "FLAG CONFLICT"
                reason = "Incompatible or uncertain value without sufficiently trusted temporal update"
                status = "conflict"
        elif same:
            reason = "Historical interval before existing fact" if future else "New non-overlapping validity interval"
        mid = c.execute(
            "INSERT INTO memories(entity,attribute,value,context,effective,until_date,status,confidence,evidence,depends) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            (d["entity"], d["attribute"], d["value"], d["context"], effective, end,
             status, reliability, json.dumps([evidence]), json.dumps(dep))).lastrowid
        c.execute("INSERT INTO events(action,memory_id,reason,related) VALUES(?,?,?,?)",
                  (action, mid, reason, json.dumps([r["id"] for r in related])))
        return dict(action=action, id=mid, reason=reason, nli=nli)

def snapshot():
    with connect() as c:
        rr = rows(c)
        ee = [dict(r) for r in c.execute("SELECT * FROM events ORDER BY id DESC")]
    for r in rr:
        for k in ("evidence", "depends"):
            r[k] = json.loads(r[k])
    for e in ee:
        e["related"] = json.loads(e["related"])
    g = nx.DiGraph()
    for r in rr:
        g.add_node(str(r["id"]), kind="memory")
        g.add_edge("entity:" + r["entity"], str(r["id"]), kind="has_fact")
        for dep in r["depends"]:
            g.add_edge(str(r["id"]), str(dep), kind="depends_on")
        for ev in r["evidence"]:
            g.add_edge("source:" + ev["source"], str(r["id"]), kind="supports")
    for e in ee:
        if e["action"] in ("REPLACE", "MODIFY", "FLAG CONFLICT"):
            for old in e["related"]:
                if old != e["memory_id"]:
                    g.add_edge(str(e["memory_id"]), str(old), kind=e["action"])
    return dict(memories=rr, events=ee,
                graph={"nodes": [dict(id=n, **a) for n, a in g.nodes(data=True)],
                       "edges": [dict(source=u, target=v, **a) for u, v, a in g.edges(data=True)]})

def query(q, context="", as_of=None):
    as_of = date.fromisoformat(as_of or date.today().isoformat()).isoformat()
    rr = snapshot()["memories"]
    tokens = set(re.findall(r"\w+", norm(q))) - {
        "what", "which", "does", "is", "the", "use", "uses", "in",
        "currently", "version", "of", "a", "for", "at", "on"}
    semantic = {}
    if ai.MODE == "ai":
        semantic = {rr[i]["id"]: v for i, v in ai.rank(
            q, [r["entity"] + " " + r["attribute"] + " " + r["value"] for r in rr])}
    def score(r):
        if ai.MODE == "ai":
            return semantic.get(r["id"], 0)
        words = set(re.findall(r"\w+", norm(r["entity"] + " " + r["attribute"] + " " + r["value"])))
        return len(tokens & words) / max(1, len(tokens))
    eligible = [r for r in rr if r["status"] == "accepted"
                and r["effective"] <= as_of
                and (not r["until_date"] or as_of < r["until_date"])
                and (not context or norm(r["context"]) == norm(context))
                and score(r) > (.25 if ai.MODE == "ai" else 0)]
    for r in eligible:
        r["retrieval_score"] = round(score(r), 3)
    eligible.sort(key=lambda r: (score(r), r["confidence"]), reverse=True)
    eligible = eligible[:8]
    conflicts = [r for r in rr if r["status"] == "conflict"
                 and r["effective"] <= as_of
                 and any(all(norm(r[k]) == norm(e[k]) for k in ("entity", "attribute", "context"))
                         for e in eligible)]
    valid_ids = {r["id"] for r in rr if r["status"] == "accepted"
                 and r["effective"] <= as_of
                 and (not r["until_date"] or as_of < r["until_date"])}
    warnings = [f"Memory #{r['id']} depends on inactive memory #{i}"
                for r in eligible for i in r["depends"] if i not in valid_ids]
    return dict(answer="; ".join(
        f"{r['entity']} — {r['attribute']}: {r['value']} ({r['context']})"
        for r in eligible) or "No matching valid memory found.",
        memories=eligible, conflicts=conflicts, warnings=warnings, as_of=as_of)

def reset():
    with connect() as c:
        c.execute("DELETE FROM events")
        c.execute("DELETE FROM memories")

def demo():
    base = dict(entity="Server A", attribute="Python version", context="production",
                source="Deployment log", reliability=.95, update=False, depends=[])
    for extra in [
        dict(value="3.10", effective="2026-01-01"),
        dict(value="3.12", effective="2026-03-01", update=True),
        dict(value="3.10", effective="2026-04-01", source="Unverified chat", reliability=.45),
        dict(value="3.11", effective="2026-05-01", context="testing"),
        dict(value="3.12", effective="2026-06-01", source="CI report", reliability=.9),
    ]:
        ingest(base | extra)
    return snapshot()
