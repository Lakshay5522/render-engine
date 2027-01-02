"""Writes story.json for 'Shadows Take One Step A Night'.
usage: python projects/shadows-step/make_story.py   (run from the studio folder)"""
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

DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
PLAZA_DAY = {"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}

SCENES = {
    "aerial":  dict(set="aerialKingdoms", look="DAY_SUN", shadow={"focus": [0, 0, -600], "extent": 700}),
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "dusk":    dict(set="fireStreet", setParams={"houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":   dict(set="fireStreet", setParams={"houses": {"lit": 0.75}}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":   dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=PLAZA_DAY, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaN":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen": dict(set="kitchen", setParams={"chairs": []}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "bed":     dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 2, -3], "extent": 26}),
    "field":   dict(set="nightField", look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -6], "extent": 50}),
    "fieldD":  dict(set="nightField", look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -6], "extent": 50}),
    "court":   dict(set="fireCourtyard", look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 50}),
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
def SHADOW(x, z, w=1.8, d=0.75, rot=0, col="#17131c"):
    """a kid's shadow on the ground: a flat dark slab"""
    return [dict(shape="box", pos=[x, 0.04, z], size=[w, 0.06, d], color=col, rotY=rot)]
def CHALK(x, z):
    return [dict(shape="box", pos=[x, 0.04, z], size=[2.2, 0.05, 0.12], color="#f2f0e8"),
            dict(shape="box", pos=[x, 0.04, z + 1.1], size=[2.2, 0.05, 0.12], color="#f2f0e8")]
def BOX(x, z, lid=True):
    it = [dict(shape="box", pos=[x, 0.8, z], size=[2.6, 1.6, 2.0], color="#b98a54"),
          dict(shape="box", pos=[x, 1.62, z], size=[2.7, 0.12, 2.1], color="#9a7040")]
    if lid:
        it.append(dict(shape="box", pos=[x, 2.5, z - 1.1], size=[2.6, 1.4, 0.12], color="#a87c48", rotX=-24))
    return it
def MARBLE(x, y, z, col="#3a8fd0"):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.22, 0.22], color=col)]
def WRAPPER(x, y, z):
    return [dict(shape="box", pos=[x, y, z], size=[0.6, 0.05, 0.42], color="#e8d24a", rotY=18)]
def BUTTON(x, y, z):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.2, 0.08], color="#c0392b")]
def STAR(x, y, z):
    return [dict(shape="box", pos=[x, y, z], size=[0.5, 0.06, 0.5], color="#f4e6a0", rotY=20),
            dict(shape="box", pos=[x, y, z], size=[0.5, 0.06, 0.5], color="#f4e6a0", rotY=65)]
def LAMP(x, z, h=6.0):
    return [dict(shape="cyl", pos=[x, h / 2, z], size=[0.18, h], color="#3a3226"),
            dict(shape="box", pos=[x, h + 0.3, z], size=[1.0, 1.0, 1.0], color="#ffe9a8")]
def ROCK(x, z):
    return [dict(shape="box", pos=[x, 0.45, z], size=[1.5, 0.9, 1.2], color="#8a8a92", rotY=22)]
def WHISTLE(x, y, z):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.18, 0.55], color="#c8ccd6", rotZ=80)]
def RING(x, y, z):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.3, 0.08], color="#f2c230")]
def TOOTH(x, y, z):
    return [dict(shape="box", pos=[x, y, z], size=[0.28, 0.34, 0.2], color="#f6f2e8")]
def MOON(x, y, z, r=9):
    return [dict(shape="cyl", pos=[x, y, z], size=[r, 0.3], color="#f4f0dc", rotX=90)]
def BED(x, z):
    return [dict(shape="box", pos=[x, 0.7, z], size=[5.0, 1.4, 9.0], color="#b8564e"),
            dict(shape="box", pos=[x, 3.0, z - 4.6], size=[5.4, 6.0, 0.6], color="#6a4a30"),
            dict(shape="box", pos=[x, 1.62, z - 3.0], size=[2.8, 0.5, 1.7], color="#f0ece4"),
            dict(shape="box", pos=[x, 1.65, z + 1.0], size=[4.8, 0.5, 5.2], color="#7a9ac8")]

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

KIDS = lambda seed=3, cheer=0.3: [crowd([-8, -22, 6, -6], 18, "water", 0, cheer, seed, mood="calm"),
                                    crowd([-8, -22, 6, -6], 12, "fire", 0, cheer, seed + 5, mood="calm")]

# ================================================================ A. the law (0-62)
S("aerial", 0, "aerial", [], cam([0, 0, -300], [0, 175, 130], push=0.06, whip=60),
  sound="hit", sfx=[{"type": "whoosh_air", "at": 0}])

S("the_law", 3, "street",
  [A("me", -1.6, -2.4, 14, "neutralTalk"), A("tara", 2.2, -3.6, -16, "happyArcs", talk=False),
   A("bittu", 5.2, -4.4, -26, "happyArcs", talk=False)],
  wide(0, -3, side=3.4, dist=17, h=5.4, ty=4.0, push=0.18, whip=26),
  vfx=[props(*SHADOW(-0.9, -1.8), *SHADOW(3.0, -3.0), *SHADOW(5.9, -3.9))], crowds=KIDS(3),
  sound="hit", sfx=[{"type": "whoosh_air", "at": 0}])

S("chalk", 13, "street",
  [A("tara", 1.4, -2.0, -14, "neutralTalk", clips=[("reachForward", 15)]),
   A("bittu", 4.4, -2.8, -24, "smug", talk=False)],
  med(2.4, -2.4, side=2.6, dist=10.0, push=0.14, whip=-22),
  vfx=[props(*CHALK(2.4, -1.4), *SHADOW(3.2, -2.2))],
  sfx=[{"type": "pop_soft_in", "at": 0}])

S("bed_side", 21, "bed", [A("me", -4.2, -3.4, 18, "worried", faces=[(26, "nervous")])],
  kwide(-4.2, -3.4, side=3.4, dist=12.0, h=4.8, ty=3.8, push=0.16),
  vfx=[props(*BED(-4.2, -2.2))])

S("lamp_on", 30, "kitchen",
  [A("me", -4.6, -3.6, 22, "worried", faces=[(34, "nervous")])],
  kmed(-4.6, -3.6, side=2.2, dist=9.8, push=0.12, whip=24),
  vfx=[props(*LAMP(-2.2, -4.4)), {"type": "flame", "pos": [-2.2, 6.6, -4.4], "size": 0.9, "light": 7}],
  sound="hit")

S("one_rule", 38, "street", [A("me", -1.6, -2.4, 14, "angryTalk", clips=[("pointUp", 39)])],
  close(-1.6, -2.4, side=1.6, dist=8.2, push=0.06, whip=22),
  vfx=[props(*SHADOW(-0.9, -1.8))], sfx=[{"type": "pop_b", "at": 0}])

S("arm_length", 43, "street",
  [A("me", -1.6, -2.4, 14, "neutralTalk", faces=[(50, "smug")], clips=[("reachForward", 43)])],
  med(-1.6, -2.4, side=2.2, dist=10.4, push=0.14),
  vfx=[props(*SHADOW(-0.9, -1.8), dict(shape="box", pos=[-1.6, 3.2, -1.6], size=[3.2, 0.12, 0.12], color="#f2f0e8"))])

S("weird_part", 53, "street", [A("me", -1.6, -2.4, 14, "smug", faces=[(57, "deadpan")])],
  close(-1.6, -2.4, side=1.6, dist=8.0, push=0.05, whip=-22),
  vfx=[props(*SHADOW(-0.9, -1.8))], sound="hit")

S("wrong_way", 58, "street", [A("me", -1.6, -2.4, 14, "deadpan")],
  cam([0.4, 2.0, -2.0], [3.6, 4.2, 7.4], push=0.1),
  vfx=[props(*SHADOW(-1.0, -4.6))], sfx=[{"type": "whoosh_short", "at": 0}])

# ================================================================ B. the narrator (63-155)
S("midnight_step", 63, "night", [A("me", -1.6, -2.4, 14, "neutralTalk")],
  med(-1.6, -2.4, side=2.4, dist=10.6, push=0.14, whip=26),
  vfx=[props(*SHADOW(-1.0, -4.4))], sfx=[{"type": "whoosh_air", "at": 0}])

S("away", 73, "night", [A("me", -1.6, -2.4, 14, "worried", talk=False)],
  cam([-0.4, 2.0, -4.6], [2.2, 4.0, 2.0], push=0.08),
  vfx=[props(*SHADOW(-1.0, -4.4))], sound="hit")

S("always_away", 76, "night", [A("me", -1.6, -2.4, 14, "worried")],
  close(-1.6, -2.4, side=1.6, dist=8.0, push=0.05),
  vfx=[props(*SHADOW(-1.0, -4.4))])

S("always_last", 78, "street",
  [A("me", -1.0, -6.0, 10, "neutralTalk", faces=[(84, "deadpan")]),
   A("tara", 0.8, -6.2, -8, "happyArcs", talk=False), A("bittu", 2.4, -6.4, -16, "happyArcs", talk=False)],
  med(0.8, -6.2, side=2.6, dist=10.4, push=0.12, whip=24),
  vfx=[props(*SHADOW(-0.2, -5.4))], crowds=KIDS(7),
  sfx=[{"type": "whoosh_short", "at": 0}])

S("last_in_line", 85, "street",
  [A("me", -1.0, -6.0, 10, "deadpan"), A("tara", 0.8, -6.2, -8, "happyArcs", talk=False)],
  wide(0.4, -6, side=4.0, dist=14, h=5.4, ty=3.8, push=0.16),
  vfx=[props(*SHADOW(-0.2, -5.4))], crowds=KIDS(11))

S("last_picked", 88, "street",
  [A("me", -2.6, -5.0, 16, "deadpan"), A("bittu", 1.6, -5.6, -14, "laugh", talk=False),
   A("tara", 3.4, -5.8, -22, "laugh", talk=False)],
  med(-1.4, -5.2, side=2.4, dist=10.6, push=0.14),
  vfx=[props(*SHADOW(-1.8, -4.4))])

S("noon_shadow", 90, "plaza", [A("me", -1.2, -3.0, 12, "deadpan")],
  med(-1.2, -3.0, side=2.4, dist=10.6, push=0.12, whip=-24),
  vfx=[props(*SHADOW(-2.6, -4.6))], sound="hit")

S("slow_shade", 97, "street",
  [A("me", -1.6, -2.4, 14, "deadpan"), A("bittu", 1.8, -3.4, -16, "laugh", talk=False),
   A("tara", 3.8, -3.8, -24, "laugh", talk=False)],
  med(-0.6, -3.0, side=2.8, dist=11.2, push=0.16, whip=26),
  vfx=[props(*SHADOW(-0.9, -1.8))], crowds=KIDS(5, cheer=0.6),
  sfx=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -8}])

S("even_late", 102, "street", [A("me", -1.6, -2.4, 14, "deadpan", faces=[(106, "smug")])],
  close(-1.6, -2.4, side=1.6, dist=8.0, push=0.05),
  vfx=[props(*SHADOW(-1.0, -3.2))])

S("grandma_says", 107, "kitchen",
  [A("grandma", -5.4, -4.6, 46, "dotSmile"), A("me", -2.8, -3.4, 16, "neutralTalk", talk=False)],
  kmed(-4.2, -4.0, side=2.6, dist=10.4, push=0.14, whip=24),
  sfx=[{"type": "whoosh_short", "at": 0}])

S("grandma_line", 112, "kitchen", [A("grandma", -5.4, -4.6, 46, "dotSmile", faces=[(120, "happyArcs")])],
  kclose(-5.4, -4.6, side=1.5, dist=7.8, push=0.05),
  sound="hit")

S("never_knew", 123, "kitchen", [A("me", -2.8, -3.4, 16, "blank", faces=[(127, "worried")])],
  kclose(-2.8, -3.4, side=1.5, dist=7.8, push=0.05, whip=-22))

S("kept_box", 129, "kitchen",
  [A("me", -3.2, -3.2, 18, "neutralTalk", clips=[("presentPlate", 131)])],
  kmed(-3.6, -3.2, side=2.4, dist=10.0, push=0.12),
  vfx=[props(*BOX(-5.6, -3.2))], sfx=[{"type": "pop_soft_in", "at": 0}])

S("everything_in", 134, "kitchen", [A("me", -3.2, -3.2, 18, "neutralTalk")],
  cam([-4.6, 3.2, -3.0], [-2.0, 4.0, 3.4], push=0.1, fov=40),
  vfx=[props(*BOX(-5.6, -3.2), *MARBLE(-5.8, 1.9, -3.2), *WRAPPER(-5.3, 1.86, -3.0), *BUTTON(-5.9, 1.86, -3.5))],
  sfx=[{"type": "pop_soft", "at": 0}])

S("marble", 142, "kitchen", [A("me", -3.2, -3.2, 18, "neutralTalk", talk=False)],
  cam([-5.8, 2.0, -3.2], [-3.2, 2.8, 0.4], push=0.06, fov=40),
  vfx=[props(*MARBLE(-5.8, 1.95, -3.2))], sfx=[{"type": "pop_b", "at": 0}])

S("wrapper", 144, "kitchen", [A("me", -3.2, -3.2, 18, "neutralTalk", talk=False)],
  cam([-5.8, 2.0, -3.2], [-3.2, 2.8, 0.4], push=0.06, fov=40),
  vfx=[props(*WRAPPER(-5.3, 1.92, -3.0))], sfx=[{"type": "pop_c", "at": 0}])

S("button", 146, "kitchen", [A("me", -3.2, -3.2, 18, "neutralTalk", talk=False)],
  cam([-5.8, 2.0, -3.2], [-3.2, 2.8, 0.4], push=0.06, fov=40),
  vfx=[props(*BUTTON(-5.9, 1.92, -3.5))], sfx=[{"type": "pop_soft", "at": 0}])

S("never_lost", 148, "kitchen", [A("me", -3.2, -3.2, 18, "smug", faces=[(152, "bigHappy")])],
  kclose(-3.2, -3.2, side=1.5, dist=7.8, push=0.05, whip=22), sound="hit")

# ================================================================ C. the turn (156-196)
S("shadow_night", 156, "fieldD", [A("me", 0, -2.0, 10, "neutralTalk", faces=[(159, "worried")])],
  wide(0, -2, side=4.5, dist=20, h=6, ty=4.4, push=0.18, whip=30),
  vfx=[props(*MOON(0, 30, -90, 11), *SHADOW(-0.8, -2.8))],
  crowds=KIDS(5), sound="hit", sfx=[{"type": "transition", "at": 0}])

S("moon_low", 161, "fieldD", [], cam([0, 40, -60], [0, 4, 2], push=0.1, fov=44),
  vfx=[props(*MOON(0, 36, -70, 12))], sfx=[{"type": "whoosh_short", "at": 0}])

S("thousand_steps", 170, "fieldD",
  [A("me", 0, -2.0, 10, "worried"), A("tara", 3.0, -3.0, -14, "worried", talk=False),
   A("bittu", 5.6, -3.6, -22, "worried", talk=False)],
  wide(0, -2, side=-4.0, dist=22, h=6.4, ty=4.2, push=0.16),
  vfx=[props(*MOON(0, 34, -80, 11), *SHADOW(-0.8, -2.8), *SHADOW(2.2, -3.8), *SHADOW(4.8, -4.4))],
  crowds=KIDS(9))

S("bell_rang", 179, "plazaN", [A("me", 0, -3.0, 12, "worried")],
  wide(0, -3, side=3.6, dist=18, h=5.6, ty=4.2, push=0.18),
  crowds=KIDS(13), sound="hit", sfx=[{"type": "transition", "at": 0}])

S("town_woke", 184, "field",
  [A("me", 0, -2.0, 10, "scream"), A("tara", 3.0, -3.0, -14, "scream", talk=False)],
  wide(0, -2, side=4.4, dist=20, h=6, ty=4.4, push=0.2, whip=-28),
  vfx=[props(*MOON(0, 34, -80, 11))],
  crowds=[crowd([-8, -22, 6, -6], 20, "water", 0, 0.3, 5, mood="panic"),
          crowd([-8, -22, 6, -6], 14, "fire", 0, 0.3, 9, mood="panic")],
  sfx=[{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -3}])

S("at_the_door", 189, "kitchen",
  [A("me", -3.0, -3.6, 18, "scream", faces=[(194, "hollowShock")])],
  kmed(-3.4, -3.4, side=2.4, dist=10.2, push=0.16, whip=24),
  vfx=[props(*SHADOW(-4.6, -5.0))], sound="hit")

# ================================================================ D. everyone fails (197-255)
S("fastest_ran", 197, "night",
  [A("tara", 1.0, 3.0, None, "scream", clips=[("runLeaning", -1000)], to=[1.0, -7.0]),
   A("me", -2.6, -3.0, 12, "worried", talk=False)],
  track([1.0, 3.6, 3.0], [4.4, 4.6, 12.0], [0, 0, -10.0], push=0.05),
  vfx=[props(*SHADOW(1.6, 2.2))], crowds=KIDS(17, cheer=0.0),
  sfx=[{"type": "whoosh_air", "at": 0}])

S("kept_up", 203, "night", [A("tara", 1.0, -5.0, 0, "scream", clips=[("runLeaning", -1000)])],
  cam([1.0, 2.0, -5.0], [3.4, 4.4, 3.0], push=0.1),
  vfx=[props(*SHADOW(1.6, -4.2))], sound="hit")

S("mayor_lamps", 207, "court",
  [A("mayor", 0, -4.0, 0, "angryTalk", clips=[("armsUp", 207)])],
  wide(0, -4, side=4.4, dist=18, h=5.6, ty=4.2, push=0.18, whip=-26),
  vfx=[props(*LAMP(-3.4, -6.0), *LAMP(3.4, -6.0), *LAMP(-5.4, -3.0), *LAMP(5.4, -3.0)),
       {"type": "flame", "pos": [-3.4, 6.6, -6.0], "size": 0.9, "light": 6},
       {"type": "flame", "pos": [3.4, 6.6, -6.0], "size": 0.9, "light": 6},
       {"type": "flame", "pos": [-5.4, 6.6, -3.0], "size": 0.9, "light": 6},
       {"type": "flame", "pos": [5.4, 6.6, -3.0], "size": 0.9, "light": 6}],
  crowds=KIDS(21), sound="hit", sfx=[{"type": "transition", "at": 0}])

S("didnt_help", 213, "court", [A("mayor", 0, -4.0, 0, "worried", faces=[(215, "hollowShock")])],
  close(0, -4.0, side=1.8, dist=8.6, h=4.8, ty=4.6, push=0.05),
  vfx=[props(*LAMP(-3.4, -6.0))])

S("stood_on", 216, "night",
  [A("bittu", 2.4, -3.4, -16, "grittedAngry", clips=[("shrugOut", 216)]),
   A("tara", -1.2, -3.2, 14, "worried", talk=False)],
  med(0.6, -3.3, side=2.6, dist=10.4, push=0.14, whip=24),
  vfx=[props(*SHADOW(2.4, -2.8), *SHADOW(-1.2, -2.6))])

S("stepped_anyway", 224, "night", [A("bittu", 2.4, -3.4, -16, "hollowShock")],
  cam([2.4, 0.5, -3.9], [5.6, 3.2, -0.6], push=0.1),
  vfx=[props(*SHADOW(2.4, -3.9))], sound="hit")

S("bittu_rock", 228, "night",
  [A("bittu", 2.4, -3.4, -16, "grittedAngry", faces=[(238, "worried")], clips=[("reachForward", 233)])],
  med(2.4, -3.4, side=2.4, dist=10.2, push=0.12),
  vfx=[props(*ROCK(2.4, -1.8), *SHADOW(2.4, -4.2))])

S("past_rock", 241, "night", [A("bittu", 2.4, -3.4, -16, "hollowShock", talk=False)],
  cam([2.4, 0.8, -2.6], [4.8, 4.4, 4.0], push=0.08),
  vfx=[props(*ROCK(2.4, -1.8), *SHADOW(2.4, -4.6))], sfx=[{"type": "pop_soft", "at": 0}])

S("one_by_one", 247, "field",
  [A("me", 0, -2.0, 10, "worried"), A("tara", 3.2, -3.0, -14, "worried", talk=False),
   A("bittu", 5.8, -3.6, -22, "worried", talk=False)],
  wide(0, -2, side=4.6, dist=21, h=6.2, ty=4.2, push=0.18, whip=-28),
  vfx=[props(*SHADOW(-0.8, -2.8), *SHADOW(2.2, -3.8), *SHADOW(4.8, -4.4), *MOON(0, 34, -80, 11))],
  crowds=KIDS(25), sound="hit")

# ================================================================ E. the reframe (256-328)
S("understood", 256, "field", [A("me", 0, -2.0, 10, "blank", faces=[(259, "bigHappy")])],
  close(0, -2.0, side=1.7, dist=8.2, push=0.05, whip=22),
  vfx=[props(*SHADOW(-0.8, -2.8))], sound="hit")

S("grandma_again", 260, "kitchen", [A("grandma", -5.4, -4.6, 46, "dotSmile")],
  kclose(-5.4, -4.6, side=1.5, dist=7.8, push=0.05),
  sfx=[{"type": "pop_soft_in", "at": 0}])

S("not_take", 271, "field",
  [A("me", 0, -2.0, 10, "neutralTalk", faces=[(275, "happyArcs")])],
  wide(0, -2, side=4.0, dist=20, h=6, ty=4.4, push=0.16),
  vfx=[props(*SHADOW(-0.8, -2.8), *MOON(0, 34, -80, 11))], crowds=KIDS(29))

S("walking_home", 278, "field",
  [A("me", 0, -2.0, 10, "happyArcs", talk=False), A("tara", 3.2, -3.0, -14, "bigHappy", talk=False),
   A("bittu", 5.8, -3.6, -22, "bigHappy", talk=False)],
  wide(0, -2, side=-4.2, dist=21, h=6.2, ty=4.2, push=0.18, whip=26),
  vfx=[props(*SHADOW(-0.8, -2.8), *SHADOW(2.2, -3.8), *SHADOW(4.8, -4.4), *MOON(0, 34, -80, 11))],
  crowds=KIDS(31), sfx=[{"type": "whoosh_air", "at": 0}])

S("bittu_whistle", 288, "field",
  [A("bittu", 5.8, -3.6, -22, "bigHappy", clips=[("presentPlate", 290)])],
  close(5.8, -3.6, side=1.7, dist=8.4, h=4.8, ty=4.6, push=0.05),
  vfx=[props(*WHISTLE(5.0, 3.6, -3.2), *SHADOW(4.8, -4.4))],
  sfx=[{"type": "pop_b", "at": 0}])

S("tara_ring", 295, "field", [A("tara", 3.2, -3.0, -14, "bigHappy", clips=[("presentPlate", 296)])],
  close(3.2, -3.0, side=1.7, dist=8.4, h=4.8, ty=4.6, push=0.05, whip=-22),
  vfx=[props(*RING(2.4, 3.7, -2.6), *SHADOW(2.2, -3.8))],
  sfx=[{"type": "pop_c", "at": 0}])

S("someone_tooth", 301, "field", [A("me", 0, -2.0, 10, "bigHappy", talk=False)],
  cam([1.6, 2.4, -1.6], [3.2, 3.4, 4.0], push=0.08),
  vfx=[props(*TOOTH(1.6, 3.3, -1.6))], sfx=[{"type": "pop_soft", "at": 0}])

S("and_mine", 305, "field", [A("me", 0, -2.0, 10, "worried", faces=[(307, "deadpan")])],
  close(0, -2.0, side=1.7, dist=8.2, push=0.05, whip=22))

S("still_away", 307, "field", [A("me", 0, -2.0, 10, "deadpan", talk=False)],
  cam([0, 2.4, -2.6], [3.2, 4.4, 6.0], push=0.1),
  vfx=[props(*SHADOW(-1.0, -5.2), *MOON(0, 34, -80, 11))], sound="hit")

S("never_lost_any", 312, "field", [A("me", 0, -2.0, 10, "worried")],
  med(0, -2.0, side=2.4, dist=10.4, push=0.12),
  vfx=[props(*BOX(1.6, -1.4))])

S("box_full", 317, "field", [A("me", 0, -2.0, 10, "worried", talk=False)],
  cam([0.8, 2.6, -1.4], [3.0, 3.8, 3.6], push=0.08),
  vfx=[props(*BOX(1.6, -1.4), *MARBLE(1.6, 1.85, -1.4), *WRAPPER(1.2, 1.8, -1.6), *BUTTON(2.0, 1.8, -1.2))],
  sfx=[{"type": "pop_soft_in", "at": 0}])

# ================================================================ F. the act (329-399)
S("opened_box", 329, "field", [A("me", 0, -2.0, 10, "neutralTalk", clips=[("reachForward", 331)])],
  cam([0.8, 2.8, -1.4], [3.2, 4.0, 3.8], push=0.1, whip=24),
  vfx=[props(*BOX(1.6, -1.4, lid=False), *MARBLE(1.6, 1.85, -1.4))],
  sound="hit")

S("marbles_fall", 334, "field", [A("me", 0, -2.0, 10, "neutralTalk", talk=False)],
  cam([1.4, 2.2, -1.4], [3.4, 3.2, 3.6], push=0.06),
  vfx=[props(*MARBLE(1.2, 0.2, -1.0), *MARBLE(2.0, 0.2, -1.8), *MARBLE(1.6, 0.2, -0.6))],
  sfx=[{"type": "pop_b", "at": 0}])

S("wrappers_fall", 336, "field", [A("me", 0, -2.0, 10, "neutralTalk", talk=False)],
  cam([1.4, 2.2, -1.4], [3.4, 3.2, 3.6], push=0.06),
  vfx=[props(*WRAPPER(1.2, 0.1, -1.2), *WRAPPER(2.1, 0.1, -1.5), *WRAPPER(1.6, 0.1, -0.4))],
  sfx=[{"type": "pop_c", "at": 0}])

S("buttons_fall", 338, "field", [A("me", 0, -2.0, 10, "neutralTalk", talk=False)],
  cam([1.4, 2.2, -1.4], [3.4, 3.2, 3.6], push=0.06),
  vfx=[props(*BUTTON(1.3, 0.12, -1.1), *BUTTON(2.0, 0.12, -1.7), *BUTTON(1.7, 0.12, -0.5))],
  sfx=[{"type": "pop_soft", "at": 0}])

S("threw_them", 340, "field",
  [A("me", 0, -2.0, 10, "neutralTalk", faces=[(344, "bigHappy")], clips=[("castForward", 341)])],
  med(0, -2.0, side=2.6, dist=10.8, push=0.14, whip=-26),
  vfx=[props(*BOX(1.6, -1.4, lid=False), *MARBLE(1.2, 0.2, -1.0), *WRAPPER(2.1, 0.1, -1.5), *BUTTON(2.0, 0.12, -1.7))],
  sound="hit")

S("shadow_stopped", 347, "field", [A("me", 0, -2.0, 10, "blank", talk=False)],
  cam([-1.0, 0.5, -4.0], [-4.2, 3.2, -0.8], push=0.08),
  vfx=[props(*SHADOW(-1.0, -4.0))], sfx=[{"type": "pop_soft_in", "at": 0}])

S("turned", 351, "field", [A("me", 0, -2.0, 10, "blank", talk=False)],
  cam([-1.0, 0.5, -3.6], [-4.2, 3.2, -0.4], push=0.08),
  vfx=[props(*SHADOW(-1.0, -3.6, rot=70))], sound="hit")

S("one_step", 355, "field", [A("me", 0, -2.0, 10, "blank", faces=[(358, "worried")])],
  cam([-1.0, 0.5, -3.2], [-4.2, 3.2, 0.0], push=0.08),
  vfx=[props(*SHADOW(-1.0, -3.2))])

S("another_step", 361, "field", [A("me", 0, -2.0, 10, "worried", talk=False)],
  cam([-0.8, 0.5, -2.8], [-4.0, 3.2, 0.4], push=0.08),
  vfx=[props(*SHADOW(-0.8, -2.8))])

S("at_my_feet", 363, "field", [A("me", 0, -2.0, 10, "worried", faces=[(369, "bigHappy")])],
  med(0, -2.0, side=2.2, dist=9.6, push=0.12, whip=22),
  vfx=[props(*SHADOW(-0.8, -2.6))])

S("paper_star", 374, "field", [A("me", 0, -2.0, 10, "bigHappy", talk=False)],
  cam([0.4, 3.2, -1.8], [2.4, 3.8, 3.4], push=0.08),
  vfx=[props(*STAR(0.4, 3.5, -1.8))], sfx=[{"type": "pop_b", "at": 0}])

S("grandma_folded", 377, "kitchen",
  [A("grandma", -5.4, -4.6, 46, "dotSmile", faces=[(383, "happyArcs")]),
   A("me", -2.8, -3.4, 16, "bigHappy", talk=False)],
  kmed(-4.2, -4.0, side=2.6, dist=10.4, push=0.14),
  vfx=[props(*STAR(-4.4, 3.6, -4.0))], sfx=[{"type": "whoosh_short", "at": 0}])

S("thought_kept", 387, "field", [A("me", 0, -2.0, 10, "worried", faces=[(391, "blank")])],
  close(0, -2.0, side=1.7, dist=8.2, push=0.05),
  vfx=[props(*STAR(0.3, 3.4, -1.8))])

S("lost_same_week", 393, "field", [A("me", 0, -2.0, 10, "blank", faces=[(397, "smug")])],
  close(0, -2.0, side=1.7, dist=8.2, push=0.05, whip=-22), sound="hit")

# ================================================================ G. the coda (400-432)
S("now_square", 400, "plazaN",
  [A("me", 0, -2.0, 12, "happyArcs"), A("tara", 2.6, -3.2, -14, "happyArcs", talk=False),
   A("bittu", 4.8, -3.8, -22, "happyArcs", talk=False)],
  wide(0, -3, side=4.2, dist=20, h=6, ty=4.4, push=0.18),
  vfx=[props(*SHADOW(-0.8, -2.8), *SHADOW(1.8, -3.8), *SHADOW(4.0, -4.4))],
  crowds=[crowd([-8, -20, 8, -5], 18, "water", 0, 0.2, 5, mood="calm"),
          crowd([-8, -20, 8, -5], 12, "fire", 0, 0.2, 9, mood="calm")],
  sound="hit")

S("kids_wait", 415, "plazaN",
  [A("tara", 2.6, -3.2, -14, "happyArcs"), A("bittu", 4.8, -3.8, -22, "bigHappy", talk=False)],
  med(3.4, -3.4, side=2.4, dist=10.2, push=0.14, whip=24),
  vfx=[props(*SHADOW(1.8, -3.8), *SHADOW(4.0, -4.4))])

S("first_to_arrive", 424, "plazaN", [A("me", 0, -2.0, 12, "smug", faces=[(428, "bigHappy")])],
  close(0, -2.0, side=1.7, dist=8.2, push=0.05),
  vfx=[props(*SHADOW(-0.8, -2.4), *STAR(0.4, 3.4, -1.6))], sound="hit")

out = {"audio": "audio/shadows-step.wav", "names": [], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(out, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"wrote story.json: {len(shots)} shots, last cue {shots[-1]['cue']} (of {len(W)} words)")
