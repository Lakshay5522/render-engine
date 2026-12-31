"""Writes story.json for 'I Brought A Microwave To A Castle...'.
usage: python projects/microwave-castle/make_story.py   (run from the studio folder)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [0.5, 0.6, 0.7], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}

SCENES = {
    "aerial":  dict(set="aerialKingdoms", look="DAY_SUN", shadow={"focus": [0, 0, -600], "extent": 700}),
    "kitchen": dict(set="kitchen", setParams={"chairs": []}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "court":   dict(set="fireCourtyard", look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 50}),
    "courtN":  dict(set="fireCourtyard", look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 50}),
    "bed":     dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 2, -3], "extent": 26}),
}

# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a

TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c

def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=6, dist=26, h=7, ty=4.5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def kmed(x, z, side=2.4, dist=10.5, h=4.4, ty=4.0, **kw): return cam([x, ty, z], [x + side, h, z + dist], fov=40, **kw)
def kclose(x, z, side=1.5, dist=7.6, h=4.8, ty=4.6, **kw): return cam([x, ty, z], [x + side, h, z + dist], fov=40, **kw)
def kwide(x, z, side=4.6, dist=15.5, h=5.6, ty=3.8, **kw): return cam([x, ty, z], [x + side, h, z + dist], fov=44, **kw)

def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c

IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]

def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="fire", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def STEAM(pos, n=12, size=5, color="#e6e2de", op=0.3): return {"type": "steam", "pos": list(pos), "count": n, "spread": 3, "rise": 9, "size": size, "color": color, "opacity": op}
EMBERS = lambda c=(0, 12, -10), n=260, size=0.16: {"type": "embers", "count": n, "box": [60, 30, 60], "centre": list(c), "size": size}

# ---------------------------------------------------------------- props
def MICRO(x, y, z):
    """a microwave oven: pale box, dark glass window, a dial, a handle"""
    return [dict(shape="box", pos=[x, y, z], size=[2.4, 1.5, 1.8], color="#dcdce2"),
            dict(shape="box", pos=[x - 0.25, y, z + 0.93], size=[1.45, 0.95, 0.08], color="#2a2a30"),
            dict(shape="box", pos=[x + 0.85, y, z + 0.93], size=[0.4, 1.0, 0.08], color="#b4b4bc"),
            dict(shape="box", pos=[x + 0.62, y + 0.1, z + 0.98], size=[0.12, 0.9, 0.12], color="#8a8a94")]
def POT(x, y, z):
    return [dict(shape="cyl", pos=[x, y + 0.5, z], size=[1.15, 1.0], color="#3c3c46"),
            dict(shape="cyl", pos=[x, y + 1.04, z], size=[1.2, 0.12], color="#5a5a66")]
def TURNIPS(x, y, z):
    return [dict(shape="box", pos=[x + 0.55, y + 1.15, z + 0.3], size=[0.42, 0.42, 0.42], color="#efe3c4", rotY=20),
            dict(shape="box", pos=[x + 0.15, y + 1.1, z - 0.45], size=[0.38, 0.38, 0.38], color="#e2d6b4", rotY=50),
            dict(shape="box", pos=[x - 0.7, y + 1.1, z + 0.2], size=[0.4, 0.4, 0.4], color="#efe3c4", rotY=10)]
def BOWL(x, y, z):
    return [dict(shape="cyl", pos=[x, y + 0.22, z], size=[0.75, 0.42], color="#e6e0d2"),
            dict(shape="cyl", pos=[x, y + 0.42, z], size=[0.6, 0.12], color="#a8702e")]
def STACK(x, y, z, n=6):
    return [dict(shape="cyl", pos=[x, y + 0.2 + i * 0.36, z], size=[0.78, 0.3], color="#e6e0d2" if i % 2 else "#d8d0be") for i in range(n)]
def CANDLE(x, z, h=7.0, r=0.9):
    return [dict(shape="cyl", pos=[x, h / 2, z], size=[r, h], color="#f0e6c8"),
            dict(shape="cyl", pos=[x, h + 0.12, z], size=[r * 0.9, 0.24], color="#e2d6b0")]
def THRONE(x, z):
    return [dict(shape="box", pos=[x, 1.4, z], size=[4.2, 2.8, 3.4], color="#4a2a1a"),
            dict(shape="box", pos=[x, 4.6, z - 1.5], size=[4.2, 6.2, 0.7], color="#4a2a1a"),
            dict(shape="box", pos=[x, 7.9, z - 1.5], size=[4.6, 0.5, 0.9], color="#c9a227"),
            dict(shape="box", pos=[x - 1.9, 3.4, z], size=[0.5, 0.6, 3.2], color="#c9a227"),
            dict(shape="box", pos=[x + 1.9, 3.4, z], size=[0.5, 0.6, 3.2], color="#c9a227")]
def SWORD(x, y, z, tilt=18):
    return [dict(shape="box", pos=[x, y, z], size=[0.18, 3.0, 0.12], color="#c8ccd6", rotZ=tilt),
            dict(shape="box", pos=[x - 0.45, y - 1.15, z], size=[0.95, 0.18, 0.22], color="#c9a227", rotZ=tilt),
            dict(shape="box", pos=[x - 0.72, y - 1.6, z], size=[0.36, 0.65, 0.2], color="#5a3a22", rotZ=tilt)]
def BAG(x, y, z, col="#c9a227"):
    return [dict(shape="box", pos=[x, y + 0.5, z], size=[1.5, 1.1, 1.3], color=col),
            dict(shape="box", pos=[x, y + 1.12, z], size=[0.7, 0.3, 0.6], color=col)]
def HORSE(x, z, col="#8a5a3a", mane="#3a2a1e"):
    return [dict(shape="box", pos=[x, 3.3, z], size=[2.6, 2.5, 5.4], color=col),
            dict(shape="box", pos=[x, 5.0, z + 2.2], size=[1.4, 2.8, 1.4], color=col, rotX=-16),
            dict(shape="box", pos=[x, 6.5, z + 3.1], size=[1.5, 1.5, 2.4], color=col),
            dict(shape="box", pos=[x, 6.9, z + 3.3], size=[0.3, 0.5, 0.6], color=mane),
            dict(shape="box", pos=[x - 0.45, 7.4, z + 2.9], size=[0.3, 0.7, 0.3], color=col),
            dict(shape="box", pos=[x + 0.45, 7.4, z + 2.9], size=[0.3, 0.7, 0.3], color=col),
            dict(shape="box", pos=[x, 3.6, z - 2.9], size=[0.5, 2.4, 0.5], color=mane, rotX=14)] + \
           [dict(shape="cyl", pos=[x + sx * 0.95, 1.1, z + sz * 1.9], size=[0.38, 2.2], color=col) for sx in (-1, 1) for sz in (-1, 1)]
def BED(x, z):
    return [dict(shape="box", pos=[x, 0.7, z], size=[5.0, 1.4, 9.0], color="#b8564e"),
            dict(shape="box", pos=[x, 3.0, z - 4.6], size=[5.4, 6.0, 0.6], color="#6a4a30"),
            dict(shape="box", pos=[x, 1.62, z - 3.0], size=[2.8, 0.5, 1.7], color="#f0ece4"),
            dict(shape="box", pos=[x, 1.65, z + 1.0], size=[4.8, 0.5, 5.2], color="#7a9ac8")]
def BEDROOM(x, z):
    return [dict(shape="box", pos=[x - 3.6, 1.1, z - 4.2], size=[1.6, 2.2, 1.4], color="#8a6a48")]

# ---------------------------------------------------------------- shot writer
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), **over):
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS: a["talk"] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    if sfx: s["sfx"] = [dict(x) for x in sfx]
    for k, v in over.items(): s[k] = v
    shots.append(s)

# ---------------------------------------------------------------- A. the wake-up (0-39)
S("aerial", 0, "aerial", [], cam([0, 0, -300], [0, 175, 130], push=0.06, whip=60),
  sound="hit", sfx=[{"type": "whoosh_air", "at": 0}])

S("kitchen_wake", 4, "kitchen",
  [A("me", -3.4, -3.2, 22, "neutralTalk", faces=[(8, "blank")], clips=[("shrugOut", 4)]),
   A("cook", -5.2, -4.8, 55, "angryTalk", clips=[("pointUp", 16)], talk=False)],
  kwide(-3.6, -3.6, push=0.18), vfx=[props(*MICRO(-3.1, 3.2, -2.7))], sound="hit")

S("micro_hold", 10, "kitchen", [A("me", -3.4, -3.2, 22, "neutralTalk")],
  kclose(-3.4, -3.2, push=0.05, whip=26), vfx=[props(*MICRO(-3.1, 3.2, -2.7))],
  sfx=[{"type": "pop_soft_in", "at": 0}])

S("cook_shout", 15, "kitchen",
  [A("cook", -5.2, -4.8, 55, "angryTalk", faces=[(19, "grittedAngry")], clips=[("pointUp", 16)])],
  kmed(-5.2, -4.8, side=2.0, dist=9.0, push=0.12, whip=-22),
  vfx=[props(*POT(-6.4, 3.0, -3.0), *TURNIPS(-6.4, 3.0, -3.0)), STEAM([-6.4, 5.0, -3.0], n=10, size=4)],
  sound="hit", sfx=[{"type": "whoosh_air", "at": 0}])

S("pot", 21, "kitchen", [A("cook", -5.2, -4.8, 55, "angryTalk", talk=False)],
  cam([-6.4, 3.8, -3.0], [-4.0, 4.6, 1.6], push=0.1, fov=40),
  vfx=[props(*POT(-6.4, 3.0, -3.0), *TURNIPS(-6.4, 3.0, -3.0)), STEAM([-6.4, 5.0, -3.0], n=12, size=5)])

S("what_box", 24, "kitchen", [A("cook", -5.2, -4.8, 55, "angryTalk", faces=[(27, "worried")], clips=[("pointUp", 24)])],
  kclose(-5.2, -4.8, side=1.4, dist=8.2, push=0.05, whip=24),
  vfx=[props(*MICRO(-3.1, 3.2, -2.7))], sfx=[{"type": "pop_soft", "at": 0}])

S("its_micro", 30, "kitchen", [A("me", -3.4, -3.2, 22, "neutralTalk", clips=[("presentPlate", 30)])],
  kclose(-3.4, -3.2, push=0.05), vfx=[props(*MICRO(-3.1, 3.2, -2.7))])

S("is_magic", 35, "kitchen", [A("cook", -5.2, -4.8, 55, "worried", faces=[(36, "bigHappy")])],
  kclose(-5.2, -4.8, side=1.4, dist=8.2, push=0.05), vfx=[props(*MICRO(-3.1, 3.2, -2.7))],
  sfx=[{"type": "pop_soft_in", "at": 0}])

S("plugin", 38, "kitchen", [A("me", -3.4, -3.2, 22, "deadpan", clips=[("shrugOut", 38)])],
  kclose(-3.4, -3.2, push=0.04), vfx=[props(*MICRO(-3.1, 3.2, -2.7))])

# ---------------------------------------------------------------- B. no plugs (40-72)
S("no_plugs", 40, "kitchen",
  [A("me", -3.4, -3.2, 22, "neutralTalk", clips=[("shrugOut", 43)]),
   A("cook", -5.2, -4.8, 55, "blank", talk=False)],
  kwide(-3.6, -3.6, push=0.2, whip=-30), vfx=[props(*MICRO(-3.1, 3.2, -2.7))],
  sfx=[{"type": "whoosh_short", "at": 0}])

S("explain", 46, "kitchen",
  [A("me", -3.4, -3.2, 22, "neutralTalk", faces=[(50, "smug")], clips=[("presentPlate", 48)]),
   A("cook", -5.2, -4.8, 55, "worried", talk=False)],
  kmed(-3.8, -3.4, side=2.2, dist=9.8, push=0.14),
  vfx=[props(*MICRO(-3.1, 3.2, -2.7), dict(shape="box", pos=[-2.4, 4.6, -2.6], size=[0.18, 2.0, 0.18], color="#c8ccd6", rotZ=-24),
             dict(shape="box", pos=[-2.75, 5.5, -2.6], size=[0.7, 0.35, 0.2], color="#d8dce4", rotZ=-24))])

S("spoon", 50, "kitchen", [A("me", -3.4, -3.2, 22, "smug", clips=[("pointUp", 50)])],
  kclose(-3.4, -3.2, push=0.05, whip=22),
  vfx=[props(dict(shape="box", pos=[-2.4, 4.7, -2.6], size=[0.16, 1.9, 0.16], color="#c8ccd6", rotZ=-24),
             dict(shape="box", pos=[-2.78, 5.6, -2.6], size=[0.7, 0.3, 0.2], color="#d8dce4", rotZ=-24))],
  sfx=[{"type": "pop_b", "at": 0}])

S("wizard", 54, "kitchen", [A("cook", -5.2, -4.8, 55, "hollowShock", faces=[(58, "bigHappy")], clips=[("shrugOut", 55)])],
  kclose(-5.2, -4.8, side=1.4, dist=8.2, push=0.05), sound="hit")

S("kitchen_agreed", 61, "kitchen",
  [A("me", -3.4, -3.2, 22, "neutralTalk"), A("cook", -5.2, -4.8, 55, "bigHappy", talk=False)],
  kwide(-3.6, -3.6, side=5.2, dist=14.5, push=0.18, whip=-28),
  crowds=[crowd([-11, -10, 4, -4.5], 16, "fire", 55, cheer=0.5, seed=3, mood="cheer")],
  sfx=[{"type": "whoosh_air", "at": 0}])

S("king_hears", 66, "court",
  [A("king", 0, -4.5, 0, "angryTalk", faces=[(70, "worried")], clips=[("pointUp", 67)]),
   A("guard", -2.6, -3.2, 20, "neutralTalk", talk=False), A("guard2", 2.8, -3.4, -20, "neutralTalk", talk=False)],
  wide(0, -4, side=4, dist=20, h=6, ty=4.2, push=0.16, whip=30),
  vfx=[props(*THRONE(0, -4.5), *SWORD(1.9, 5.2, -4.0))],
  crowds=[crowd([-18, -18, -5, -2], 16, "fire", 20, seed=5), crowd([5, -18, 18, -2], 16, "fire", -20, seed=9)],
  sound="hit", sfx=[{"type": "transition", "at": 0}])

# ---------------------------------------------------------------- C. the Great Hall (73-169)
S("dragged", 73, "court",
  [A("me", 0, 2.0, 0, "worried", clips=[("walk", -1000)], to=[0, -5.0]),
   A("guard", -1.7, 2.6, 0, "angryTalk", clips=[("walk", -1000)], to=[-1.7, -4.4], talk=False),
   A("guard2", 1.7, 2.6, 0, "angryTalk", clips=[("walk", -1000)], to=[1.7, -4.4], talk=False)],
  track([0, 3.6, 2.0], [3.4, 4.6, 12.5], [0, 0, -7.0], push=0.05),
  vfx=[props(*THRONE(0, -6.0))],
  crowds=[crowd([-18, -18, -4.5, -1], 14, "fire", 30, seed=5), crowd([4.5, -18, 18, -1], 14, "fire", -30, seed=9)],
  sfx=[{"type": "whoosh_air", "at": 0}])

S("king_sword", 80, "court",
  [A("king", 0, -4.5, 0, "neutralTalk", faces=[(84, "angryTalk")], clips=[("handUpQuick", 82)])],
  close(0, -4.5, side=1.8, dist=9.0, h=4.8, ty=4.6, push=0.06, whip=22),
  vfx=[props(*THRONE(0, -4.5), *SWORD(1.9, 5.2, -4.0))],
  sfx=[{"type": "pop_soft_in", "at": 0}])

S("i_say", 87, "court", [A("me", 0, -0.5, 0, "neutralTalk", faces=[(97, "smug")], clips=[("presentPlate", 90)])],
  med(0, -0.5, side=2.4, dist=11.0, push=0.12),
  vfx=[props(*MICRO(0.4, 3.3, 0.4))],
  crowds=[crowd([-18, -18, -4.5, -2], 14, "fire", 30, seed=5), crowd([4.5, -18, 18, -2], 14, "fire", -30, seed=9)])

S("bowl", 92, "court", [A("king", 0, -4.5, 0, "neutralTalk", talk=False)],
  cam([0.6, 4.2, -1.6], [2.8, 4.6, 4.4], push=0.12),
  vfx=[props(*BOWL(0.6, 3.6, -1.6), dict(shape="box", pos=[0.6, 3.0, -1.6], size=[3.2, 0.5, 2.4], color="#6a4a30")),
       STEAM([0.6, 4.6, -1.6], n=10, size=4)],
  sfx=[{"type": "pop_c", "at": 0}])

S("silent", 100, "court",
  [A("me", 0, -0.5, 0, "worried"), A("king", 0, -4.5, 0, "blank", talk=False)],
  wide(0, -3, side=3.5, dist=22, h=6, ty=4.2, push=0.14),
  vfx=[props(*THRONE(0, -4.5), *SWORD(1.9, 5.2, -4.0), *MICRO(0.4, 3.3, 0.4))],
  crowds=[crowd([-18, -18, -4.5, -1], 16, "fire", 30, seed=5, mood="stunned"), crowd([4.5, -18, 18, -1], 16, "fire", -30, seed=9, mood="stunned")],
  sound="hit")

S("king_90", 104, "court", [A("king", 0, -4.5, 0, "blank", faces=[(108, "worried")])],
  close(0, -4.5, side=1.8, dist=9.0, h=4.8, ty=4.6, push=0.05, whip=-22),
  vfx=[props(*THRONE(0, -4.5))],
  sfx=[{"type": "clock_tick", "at": 0, "dur": "shot", "gain": -4}])

S("moon", 109, "court", [],
  cam([0, 46, -55], [0, 5.0, 2.0], push=0.1, fov=44),
  vfx=[props(dict(shape="cyl", pos=[0, 52, -62], size=[9, 0.3], color="#f4f0dc", rotX=90))],
  sfx=[{"type": "whoosh_short", "at": 0}])

S("knight", 115, "court", [A("knight", 3.4, -2.0, -25, "neutralTalk", clips=[("handUpQuick", 115)])],
  close(3.4, -2.0, side=1.6, dist=8.2, h=4.8, ty=4.6, push=0.05, whip=22),
  crowds=[crowd([4.5, -18, 18, -4], 10, "fire", -30, seed=9, mood="worried")],
  sfx=[{"type": "pop_soft", "at": 0}])

S("jam", 121, "court",
  [A("me", 0, -6.0, 180, "neutralTalk", clips=[("reachForward", 121)])],
  cam([0, 4.0, -7.6], [3.4, 4.6, 0.5], push=0.12, whip=26),
  vfx=[props(*CANDLE(0, -8.2)), {"type": "flame", "pos": [0, 7.4, -8.2], "size": 1.1, "light": 8},
       props(dict(shape="box", pos=[0, 4.4, -7.4], size=[0.3, 0.3, 0.5], color="#3a3a44"))],
  crowds=[crowd([-18, -18, -4.5, -4], 12, "fire", 30, seed=5, mood="worried"), crowd([4.5, -18, 18, -4], 12, "fire", -30, seed=9, mood="worried")],
  sfx=[{"type": "whoosh_air", "at": 0}])

S("candle", 126, "court", [A("me", 0, -6.0, 180, "worried")],
  cam([0, 6.0, -8.2], [1.8, 6.4, -2.4], push=0.08),
  vfx=[props(*CANDLE(0, -8.2)), {"type": "flame", "pos": [0, 7.4, -8.2], "size": 1.1, "light": 8}])

S("nothing", 131, "court", [A("me", 0, -6.0, 20, "deadpan")],
  close(0, -6.0, side=1.8, dist=8.4, h=4.8, ty=4.6, push=0.05),
  vfx=[props(*CANDLE(0, -8.2)), {"type": "flame", "pos": [0, 7.4, -8.2], "size": 1.1, "light": 8}])

S("press", 133, "court", [A("me", 0, -6.0, 20, "worried", clips=[("reachForward", 134)])],
  cam([0.5, 3.6, -6.2], [2.4, 4.2, -1.4], push=0.06),
  vfx=[props(*MICRO(1.1, 2.8, -6.0)), props(*CANDLE(0, -8.2)), {"type": "flame", "pos": [0, 7.4, -8.2], "size": 1.1, "light": 8}],
  sfx=[{"type": "click", "at": fr(135) - fr(133)}])

S("beep", 139, "court",
  [A("me", 0, -6.0, 20, "scream"), A("king", 0, -4.5, 0, "hollowShock", talk=False)],
  wide(0, -5, side=3.2, dist=18, h=5.6, ty=4.4, push=0.2, shake=IMPACT(0, 0.6)),
  vfx=[props(*MICRO(0, 2.6, -6.9), *THRONE(0, -4.5)), {"type": "flame", "pos": [0, 7.4, -8.2], "size": 1.1, "light": 8}],
  crowds=[crowd([-18, -18, -4.5, -4], 14, "fire", 30, seed=5, mood="panic"), crowd([4.5, -18, 18, -4], 14, "fire", -30, seed=9, mood="panic")],
  sound="hit", sfx=[{"type": "pop_b", "at": 0}])

S("knees", 142, "court",
  [A("me", 0, -6.0, 20, "blank"), A("king", 0, -4.5, 0, "hollowShock", talk=False)],
  wide(0, -5, side=-3.0, dist=20, h=6.4, ty=4.0, push=0.18),
  vfx=[props(*MICRO(0, 2.6, -6.9), *THRONE(0, -4.5))],
  crowds=[crowd([-18, -18, -4.5, -4], 18, "fire", 30, seed=5, mood="stunned"), crowd([4.5, -18, 18, -4], 18, "fire", -30, seed=9, mood="stunned")],
  sfx=[{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -6}])

S("king_point", 147, "court", [A("king", 0, -4.5, 0, "angryTalk", faces=[(152, "grittedAngry")], clips=[("pointUp", 152)])],
  med(0, -4.5, side=2.2, dist=10.5, push=0.12, whip=-24),
  vfx=[props(*THRONE(0, -4.5))], sound="hit", sfx=[{"type": "whoosh_short", "at": 0}])

S("thunder", 155, "court", [A("king", 0, -4.5, 0, "angryTalk", faces=[(158, "bigHappy")], clips=[("armsUp", 155)])],
  close(0, -4.5, side=1.8, dist=8.6, h=4.8, ty=4.6, push=0.06),
  vfx=[props(*THRONE(0, -4.5))], sound="hit",
  sfx=[{"type": "riser", "at": 0, "lead": 1.84}])

S("feast", 162, "court",
  [A("king", 0, -4.5, 0, "bigHappy", clips=[("armsUp", 162)], talk=False),
   A("me", 0, -0.5, 0, "worried")],
  wide(0, -3, side=4.5, dist=22, h=6.5, ty=4.4, push=0.2, whip=30),
  vfx=[props(*THRONE(0, -4.5), *MICRO(0.4, 3.3, 0.4))],
  crowds=[crowd([-18, -18, -4.5, -1], 22, "fire", 30, seed=5, mood="cheer", cheer=0.7),
          crowd([4.5, -18, 18, -1], 22, "fire", -30, seed=9, mood="cheer", cheer=0.7)],
  sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 2}])

# ---------------------------------------------------------------- D. the feast (170-211)
S("that_night", 170, "courtN",
  [A("me", -2.6, 1.0, 20, "neutralTalk", faces=[(178, "bigHappy")]),
   A("king", 0, -4.5, 0, "bigHappy", talk=False)],
  wide(0, -2, side=5.0, dist=22, h=6.4, ty=4.2, push=0.2),
  vfx=[props(*THRONE(0, -4.5), *MICRO(-2.4, 3.0, 1.6)), EMBERS((0, 14, -12), 300, 0.16)],
  crowds=[crowd([-18, -18, -5, -2], 26, "fire", 25, seed=5, mood="cheer", cheer=0.3),
          crowd([5, -18, 18, -2], 26, "fire", -25, seed=9, mood="cheer", cheer=0.3)],
  sound="hit", sfx=[{"type": "transition", "at": 0}, {"type": "fire", "at": 0, "dur": "shot", "gain": -4}])

S("forty", 174, "courtN", [A("me", -2.6, 1.0, 20, "neutralTalk", talk=False)],
  cam([-1.4, 4.2, 2.2], [-0.4, 4.4, 9.2], push=0.08),
  vfx=[props(*STACK(-1.4, 3.0, 2.2, 4)), STEAM([-1.4, 5.0, 2.2], n=12, size=5)],
  sfx=[{"type": "pop_soft", "at": 0}])

S("watched", 179, "courtN", [A("me", -2.6, 1.0, 20, "smug")],
  wide(0, -4, side=-4.0, dist=17, h=5.2, ty=4.0, push=0.14),
  vfx=[EMBERS((0, 14, -12), 260, 0.16), props(*MICRO(-2.4, 3.0, 1.6))],
  crowds=[crowd([-18, -16, -4, 2], 24, "fire", 40, seed=5, mood="calm"),
          crowd([4, -16, 18, 2], 24, "fire", -40, seed=9, mood="calm")])

S("king_ate", 184, "courtN",
  [A("king", 0, -4.5, 0, "bigHappy", faces=[(192, "laugh")])],
  med(0, -4.5, side=2.4, dist=10.5, push=0.12, whip=22),
  vfx=[props(*THRONE(0, -4.5), *BOWL(1.6, 3.0, -3.2), *BOWL(1.9, 3.0, -3.9), *BOWL(1.2, 3.0, -4.0)),
       EMBERS((0, 14, -12), 200, 0.16)],
  sfx=[{"type": "pop_c", "at": 0}])

S("king_said", 190, "courtN", [A("king", 0, -4.5, 0, "laugh", faces=[(197, "bigHappy")], clips=[("armsUp", 195)])],
  close(0, -4.5, side=1.8, dist=8.6, h=4.8, ty=4.6, push=0.05),
  vfx=[props(*THRONE(0, -4.5))], sound="hit")

S("gold_horse", 202, "courtN",
  [A("king", 0, -4.5, 0, "bigHappy", clips=[("presentPlate", 202)]),
   A("me", 2.4, 0.5, -20, "bigHappy", talk=False)],
  wide(1.4, -2.4, side=3.0, dist=17, h=5.6, ty=3.6, push=0.16),
  vfx=[props(*THRONE(0, -4.5), *BAG(1.6, 3.0, -2.2), *HORSE(5.4, -1.0)),
       EMBERS((0, 14, -12), 200, 0.16)],
  crowds=[crowd([-18, -18, -5, -2], 16, "fire", 25, seed=5, mood="cheer", cheer=0.5),
          crowd([7, -18, 18, -2], 14, "fire", -25, seed=9, mood="cheer", cheer=0.5)],
  sfx=[{"type": "money", "at": 0}])

# ---------------------------------------------------------------- E. waking up (212-245)
S("wonderful", 212, "courtN", [A("me", 2.4, 0.5, -20, "bigHappy", faces=[(216, "smug")], clips=[("armsUp", 213)])],
  close(2.4, 0.5, side=1.8, dist=8.4, h=4.8, ty=4.6, push=0.05, whip=22),
  vfx=[props(*BAG(3.0, 3.0, 0.9)), EMBERS((0, 14, -12), 200, 0.16)],
  sfx=[{"type": "pop_b", "at": 0}])

S("sneeze", 218, "courtN", [A("me", 2.4, 0.5, -20, "worried")],
  med(4.4, -0.6, side=2.6, dist=11.0, push=0.12, shake=IMPACT(fr(221) - fr(218), 0.4)),
  vfx=[props(*HORSE(5.4, -1.0)), STEAM([5.4, 6.6, 1.6], n=14, size=6)],
  sfx=[{"type": "hiss", "at": fr(221) - fr(218), "gain": -3}])

S("fell", 222, "courtN", [A("me", 2.4, 0.5, -20, "scream")],
  cam([3.6, 1.6, 3.4], [4.4, 2.6, 8.0], push=0.06, shake=IMPACT(0, 0.7)),
  vfx=[props(dict(shape="box", pos=[3.6, 0.75, 3.4], size=[2.4, 1.5, 1.8], color="#dcdce2", rotY=24),
             dict(shape="box", pos=[3.5, 1.52, 3.6], size=[1.45, 0.08, 0.95], color="#2a2a30", rotY=24))],
  sound="hit", sfx=[{"type": "pop_b", "at": 0}])

S("bed", 225, "bed",
  [A("me", -4.2, -3.4, 18, "blank", faces=[(230, "worried")], clips=[("shrugOut", 228)])],
  kwide(-4.2, -3.4, side=3.6, dist=12.5, h=4.8, ty=3.8, push=0.16),
  vfx=[props(*BED(-4.2, -2.2), *BEDROOM(-4.2, -2.2))],
  sfx=[{"type": "transition", "at": 0}])

S("turnips", 232, "bed", [A("me", -4.2, -3.4, 18, "deadpan", talk=False)],
  cam([-3.4, 3.0, -1.6], [-1.6, 3.6, 4.0], push=0.08),
  vfx=[props(*BED(-4.2, -2.2), *BAG(-3.4, 1.8, -2.4, "#c8b878"),
             dict(shape="box", pos=[-3.0, 2.95, -2.1], size=[0.45, 0.45, 0.45], color="#efe3c4", rotY=25),
             dict(shape="box", pos=[-3.8, 2.9, -2.6], size=[0.4, 0.4, 0.4], color="#e2d6b4", rotY=60))],
  sfx=[{"type": "pop_soft", "at": 0}])

S("so_that", 237, "bed", [A("me", -4.2, -3.4, 18, "deadpan", faces=[(242, "smug")])],
  kclose(-4.2, -3.4, side=1.5, dist=7.6, push=0.04),
  vfx=[props(*BED(-4.2, -2.2), *MICRO(-3.9, 3.4, -2.9))], sound="hit")

out = {"audio": "audio/microwave-castle.wav", "names": [], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(out, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"wrote story.json: {len(shots)} shots, last cue {shots[-1]['cue']} (of {len(W)} words)")
