# Générateur de levels/etape2.json — briques communes (effets, conditions, dialogues)
import json

# ---------------------------------------------------------------- effets
def toast(t, ms=None):
    e = {"type": "toast", "text": t}
    if ms: e["ms"] = ms
    return e
def narrate(title, text, image="assets/bg/painting3.jpg"): return {"type": "narrate", "title": title, "text": text, "image": image}
def give(item, n=1): return {"type": "give", "item": item, "n": n}
def take(item): return {"type": "take", "item": item}
def setf(flag, v=True): return {"type": "set", "flag": flag, "value": v}
def rem(key, v="true"): return {"type": "remember", "key": key, "value": v}
def rep(npc, n): return {"type": "rep", "npc": npc, "n": n}
def cnt(key, n=1): return {"type": "counter", "key": key, "n": n}
def qs(q): return {"type": "questStart", "quest": q}
def qd(q): return {"type": "questDone", "quest": q}
def boost(n, who="active"): return {"type": "boost", "n": n, "who": who}
def heal(n, who="active"): return {"type": "heal", "n": n, "who": who}
def dmg(n=1, who="active"): return {"type": "damage", "n": n, "who": who, "lethal": False}
def glas(n=1): return {"type": "glas", "n": n}
def wave(w): return {"type": "spawnWave", "wave": w}
def spawn(c): return {"type": "spawn", "cast": c}
def despawn(c): return {"type": "despawn", "cast": c}
def reveal(p): return {"type": "revealPlace", "place": p}
def dlg(d, npc): return {"type": "dialogue", "dialogue": d, "npc": npc}
def flip(cells): return {"type": "flipTile", "cells": ";".join(cells), "terrain": "water", "blocked": True, "label": "côté inondé"}
def xp(n, who="all"): return {"type": "xp", "n": n, "who": who}
def status(s, who="active"): return {"type": "status", "status": s, "who": who}
def move_to(place, who="active"): return {"type": "moveHero", "place": place, "who": who}
def night(): return {"type": "night"}
def bell(): return {"type": "bell"}
def victory(): return {"type": "victory"}
def stop(): return {"type": "stopMove"}
def dmgbonus(n=1, who="active"): return {"type": "dmgBonus", "n": n, "who": who, "duration": "level"}
def test(stat, diff, label, success=None, fail=None, mod=0):
    return {"type": "test", "stat": stat, "diff": diff, "mod": mod, "label": label, "success": success or [], "fail": fail or []}
def IF(c, then, els=None): return {"type": "if", "cond": c, "then": then, "else": els or []}
def rnd(ch, then, els=None): return {"type": "random", "chance": ch, "then": then, "else": els or []}
def choose(title, text, options): return {"type": "choose", "title": title, "text": text, "options": options}
def opt(label, effects, cond=None, need=None):
    o = {"label": label, "effects": effects}
    if cond: o["cond"] = cond
    if need: o["need"] = need
    return o

# ---------------------------------------------------------------- conditions
def F(f): return {"type": "flag", "flag": f}
def NF(f): return {"type": "notFlag", "flag": f}
def HAS(i): return {"type": "has", "item": i}
def NHAS(i): return {"type": "notHas", "item": i}
def MEM(k): return {"type": "memory", "key": k}
def INP(h): return {"type": "inParty", "hero": h}
def HERO(h): return {"type": "heroIs", "hero": h}
def ALL(*c): return {"type": "all", "conds": list(c)}
def ANY(*c): return {"type": "any", "conds": list(c)}
def NOT(c): return {"type": "not", "cond": c}
def CNT(k, n): return {"type": "counter", "key": k, "n": n}
def NIGHT(): return {"type": "night"}
def QST(q, s="active"): return {"type": "quest", "quest": q, "state": s}
def BLK(cell): return {"type": "tileBlocked", "cell": cell}
def ALIVE(c): return {"type": "alive", "cast": c}
def NOENEM(p): return {"type": "noEnemiesAt", "place": p}

# ---------------------------------------------------------------- dialogues
def N(s, t, nxt=None, choices=None, effects=None, variants=None, branches=None, test=None):
    n = {"s": s, "t": t, "next": nxt}
    if choices: n["choices"] = choices
    if effects: n["effects"] = effects
    if variants: n["variants"] = [{"cond": c, "t": tt} for c, tt in variants]
    if branches: n["branches"] = [{"cond": c, "next": nx} for c, nx in branches]
    if test: n["test"] = test
    return n
def C(t, nxt=None, cond=None, once=False, onceSuccess=False, effects=None, test=None, hint=None):
    c = {"t": t, "next": nxt}
    if cond: c["cond"] = cond
    if once: c["once"] = True
    if onceSuccess: c["onceSuccess"] = True
    if effects: c["effects"] = effects
    if test: c["test"] = test
    if hint: c["hint"] = hint
    return c
def T(stat, diff, label, success, fail, mod=0, se=None, fe=None):
    """test de dialogue : success / fail = nœuds ; se / fe = effets"""
    return {"stat": stat, "diff": diff, "mod": mod, "label": label, "success": success, "fail": fail, "successEffects": se or [], "failEffects": fe or []}

def act(id, icon, label, desc, effects, once=False, cond=None, need=None, hideIf=None, blocked=False):
    a = {"id": id, "icon": icon, "label": label, "desc": desc, "effects": effects}
    if once: a["once"] = True
    if cond: a["cond"] = cond
    if need: a["need"] = need
    if hideIf: a["hideIf"] = hideIf
    if blocked: a["blockedByEnemies"] = True
    return a
