"""Work folder (legacy, ab, sb, dd, jp, nw, tri, skirt .pkl) -> data/model.json + data/model.bin.gz

usage: python pack.py <work folder> <data folder>

Every part gets a rule that says how it follows the frame. Model axes: x = depth (355 = front), y = height, z = width.
rule = {"x"|"y"|"z": [share at the low end, share at the high end, low, high] or one share, "b": 1 | 2}
A share multiplies the growth of the frame in that axis: -0.5 / 0.5 sit at the two sides, 0 stays in the middle, for y 0 = floor, 1 = top.
[[place, share], ...] stretches each stretch of the part on its own.
Two different shares stretch the part between low and high. b: follows the lower edge of a 2040 base (1 whole part, 2 its low end).
"""
import collections, gzip, json, os, pickle, re, sys
import fast_simplification as fs
import numpy as np

WORK, OUT = sys.argv[1:3]
load = lambda n: pickle.load(open(os.path.join(WORK, n), "rb"))
A = lambda rows: np.array(rows, float)
AB = A([[1, 0, 0, 182], [0, 0, 1, 313], [0, -1, 0, 230], [0, 0, 0, 1]])
SB = A([[0, -1, 0, 182], [0, 0, 1, 342], [-1, 0, 0, 230], [0, 0, 0, 1]])
DD = A([[0, -1, 0, 340.8], [0, 0, 1, 552.8], [-1, 0, 0, 35], [0, 0, 0, 1]])  # same screws and nozzle as the Stealthburner
JP = A([[1, 0, 0, -91.1], [0, 0, 1, 449.5], [0, -1, 0, 130], [0, 0, 0, 1]])  # on the back of the upper rear extrusion
NW = A([[1, 0, 0, -71.75], [0, 0, 1, 152], [0, -1, 0, 91.1], [0, 0, 0, 1]])  # on the rear right post, like the M4
STOCK = ("X Carriage/Toolhead Cartridge", "X Carriage/Fan Assembly", "X Carriage/Bowden Adapter")
PAINT = ("primary", "accent", "black")
W2 = [-0.5, 0.5]
BED = {"x": W2 + [61, 289], "z": W2 + [116, 345]}
# black in the CAD, but part of the default accent scope
ACCENT = re.compile(r"Z Shaft Support - Lower|Leadscrew Block|Hotend Fan Mount")

TR = {
    "Z Shaft Support - Lower": "Z mil tutucu, alt", "Z Shaft Support - Upper": "Z mil tutucu, üst", "Z Motor Mount": "Z motor yuvası",
    "Leadscrew Block": "Vidalı mil bloğu", "Z Bearing Retainer A": "Z rulman tutucu A", "Z Bearing Retainer B": "Z rulman tutucu B",
    "Electronics Box": "Elektronik kutusu", "Electronics Box Cover": "Elektronik kutusu kapağı", "PSU Stabalizer": "Güç kaynağı desteği",
    "LCD Case Front": "Ekran kutusu, ön", "LCD Case Back": "Ekran kutusu, arka", "LCD Pivot": "Ekran mafsalı", "Mini12864 Screen": "Ekran", "Jog": "Ekran düğmesi",
    "Cable Frame Anchor": "Kablo tutucu", "Spool Holder": "Makara tutucu", "Y Shaft Support": "Y mil tutucu",
    "Front Idler - Right": "Ön avara, sağ", "Front Idler - Left": "Ön avara, sol", "Idler Spacer": "Avara burcu",
    "A Drive Unit Assembly": "A motor ünitesi", "B Drive Unit Assembly": "B motor ünitesi", "AB Belt Tensioner": "Kayış gergisi", "Belt Clips": "Kayış klipsi",
    "Y Bearing Retainer Front": "Y rulman tutucu, ön", "Y Bearing Retainer Rear": "Y rulman tutucu, arka", "X Back Brace": "X arka destek",
    "XY Joint - Left": "XY bağlantısı, sol", "XY Joint - Right": "XY bağlantısı, sağ", "X Carriage Frame": "X arabası", "probe bracket": "Sensör tutucu",
    "NEMA17": "NEMA17 motor", "NEMA17 Leadscrew 295mm": "Z motoru", "NEMA17 Short": "Ekstrüder motoru", "NEMA17 Midsize": "Ekstrüder motoru",
    "JR Mains Inlet": "Elektrik girişi", "Main board": "Anakart", "Component8": "Mikro anahtar",
    "Extruder Body": "Ekstrüder gövdesi", "Extruder Motor Plate": "Ekstrüder motor plakası", "Hotend Fan Mount": "Hotend fan yuvası",
    "Blower Housing Rear": "Üfleyici gövdesi, arka", "Blower Housing Front": "Üfleyici gövdesi, ön", "E3D V6 Body Front": "V6 gövdesi, ön", "E3D V6 Body Rear": "V6 gövdesi, arka",
    "Connector Cover": "Konnektör kapağı", "Latch": "Mandal", "Latch Shuttle": "Mandal sürgüsü", "Shuttle": "Mandal sürgüsü", "Guidler": "Baskı kolu",
    "Guilder A": "Baskı kolu A", "Guilder B": "Baskı kolu B", "Stealthburner Body": "Stealthburner gövdesi", "PCB Spacer": "Kart ara parçası",
    "Toolhead Cartridge E3D V6": "V6 kafa gövdesi", "Fan Assembly": "Fan gövdesi", "Blower casing": "Üfleyici kapağı", "Front Cover": "Ön kapak",
    "Bowden Adapter Front - DUAL": "Bowden adaptörü, ön", "Bowden Adapter Rear - IGUS": "Bowden adaptörü, arka",
    "80T Gear": "Bowden ekstrüder dişlisi", "End Plate": "Bowden ekstrüder, uç plaka", "Midsection": "Bowden ekstrüder, orta", "Motor Plate": "Bowden ekstrüder, motor plakası",
    "4010 Axial Fan": "40 mm fan", "turbine": "Üfleyici çarkı", "bottom": "Üfleyici fan", "Main Body": "Kafa ana gövdesi", "Cable Cover": "Kablo kapağı",
    "LDO-36STH20": "Ekstrüder motoru", "LED Diffuser Mask": "LED maskesi", "rgbw led pcb": "LED kartı", "MR825 Ballbearing 5x8x2": "Rulman",
    "Toolhead Revo Voron Front": "Revo gövdesi, ön", "Toolhead Revo Voron Rear": "Revo gövdesi, arka",
    "SW3dPS-fan 60x60x25 mm Carcasa Ventilador 60x60": "Elektronik kutusu fanı", "V7 wo fanV7 Fitment CAD wo fan 1.3": "Hotend soğutucu",
    "EASUN ECAS04 Bowden Collet": "Boru rakoru", "Bondtech Idler Gear": "Baskı dişlisi", "M3 Thumb Screw": "Baskı vidası",
    "40x40x10 DC Fan": "40 mm fan", "4020 Blower Fan": "Üfleyici fan",
}

TR_SRC = {
    "sb": {"Motor Plate": "Ekstrüder motor plakası", "Main Body": "Ekstrüder gövdesi"},
    "jp": {"Main Body": "Jetpack gövdesi", "Front Plate": "Jetpack ön plakası", "Motor Plate": "Jetpack motor plakası", "Rear Brace": "Jetpack arka desteği", "Bowden Retainer": "Jetpack boru tutucu",
           "Latch": "Jetpack mandalı", "Guidler": "Jetpack baskı kolu", "64T Front Pulley Gear": "Jetpack dişlisi", "Drive Pulley Spacer": "Jetpack burcu", "150mm GT2 belt loop": "Ekstrüder kayışı"},
    "nw": {"Cover ECAS04": "Nightwatch kapağı", "Mid Body": "Nightwatch gövdesi", "Motor Plate": "Nightwatch motor plakası", "Mounting Bracket": "Nightwatch bağlantısı", "Latch": "Nightwatch mandalı",
           "Shuttle": "Nightwatch sürgüsü", "Guidler:1": "Nightwatch baskı kolu", "Component44": "Nightwatch baskı kolu", "Component45": "Nightwatch baskı kolu, iç", "Logo Insert": "Nightwatch logosu", "LDO-36STH17-1004AHG": "Ekstrüder motoru"},
    "dd": {"4010 Front Mount Low": "DownDraft ön kapağı", "5015 Front Mount Low": "DownDraft ön kapağı", "4010 Fan Mount Left": "DownDraft hava kanalı, sol", "4010 Fan Mount Right": "DownDraft hava kanalı, sağ",
           "5015 Fan Mount Left": "DownDraft hava kanalı, sol", "5015 Fan Mount Right": "DownDraft hava kanalı, sağ", "5015 2510 Fan Spacer": "DownDraft fan ara parçası", "5015 Fan Spring x2": "DownDraft fan yayı",
           "Revo Voron Mount": "DownDraft hotend yuvası", "Bowden Mount Collet": "DownDraft Bowden yuvası", "Nozzle LEDx2 Mount": "DownDraft LED yuvası", "[o] LED Diffuser Mask": "LED maskesi", "[o] Neopixel Carrier": "LED yuvası",
           "4010 Blower Fan": "4010 fan", "5015 Blower Fan": "5015 fan", "2510 Axial Fan": "2510 fan", "Neopixel Mini Button PCB": "LED kartı"},
}


def group(src, p):
    """mesh group of a toolhead or extruder part, None = left out"""
    if src == "ab":
        if p.startswith("Bowden"): return None
        return "abcw" if re.search(r"^(Clockwork|Connector)", p) else "ab"
    if src == "sb": return "sbcw" if p.startswith("CW2") else "revo" if re.search(r"P6 Assembly|M3x8|PTFE", p) else "sb"
    if src == "dd":  # Bowden version with the Revo hotend of the Stealthburner CAD
        if re.search(r"^(40|50)", p):
            low = not re.search(r"Middle|High|Vindr", p)
            return "dd" + p[:2] if low else None
        return "dd" if re.search(r"Revo_Voron_Mount|Bowden_Mount_Collet|LEDx2_Mount|Diffuser|Neopixel_Carrier", p) and not p.startswith("Extras") else None
    if src == "nw" and "Cover_M10" in p or "JohnGuest" in p: return None
    return src


def material(src, p, c):
    r = tuple(round(x * 255) for x in c) if c else (160,) * 3
    if re.search(r"Threaded Insert|Heatset|Raspberry PI|SKR 1.3 v3/(?!Main board)|Needle_Bear|Needlebear", p): return None
    if src == "legacy":
        if r == (129, 129, 129): return "primary"
        if c == (1.0, 1.0, 1.0) or re.search(r"80T Gear.*/SOLID", p): return "accent"
        if "HFSB5" in p or "Corner Cube" in p: return "profile"
        if re.search(r"SKR|JR Mains|SW3dPS-fan", p): return "black"
        if "Bed Plate" in p: return "pei" if r[2] < 120 else "alu"
    if src == "ab":
        if re.search(r"^Chain Anchors|Toolheads/(E3D Revo|Mosquito|Dragon|Rapido)|Connector Covers/V1.8", p): return None
        if re.search(r"SOLID|Body (Front|Rear)|Blower Housing|Latch|Connector Covers/V2|Fan Mount", p) and not re.search(r"SHCS|DC Fan", p):
            return "accent" if r[0] > 190 else "primary"
    if src == "sb":
        if re.search(r"^(ADXL|X_Carriage)|Chain_Anchor|Cable_Cover_For_PCB", p): return None
        if re.search(r"_Printed/|Toolhead Revo Voron", p): return "accent" if r[0] > 190 else "primary"
        if "LED" in p: return "white" if r[0] > 200 else "black"
        if "Heatsink" in p: return "red"
    if src == "dd" and not re.search(r"Hardware", p) and "LED_Diff" not in p: return "accent" if r[0] > 190 else "primary"
    if src == "dd" and "LED_Diff" in p: return "white" if r[0] > 200 else "black"
    if src == "jp" and r in ((196, 53, 39), (68, 68, 68)): return "accent" if r[0] > 190 else "primary"
    if src == "nw" and not p.startswith("Hardware") and not re.search(r"Collet|Idler_Gear", p):  # colours follow the [a] in the STL names
        return "accent" if re.search(r"Cover_ECAS04|Mid Body|Motor Plate", p) else "black" if "LDO" in p else "primary"
    if src in ("jp", "nw") and re.search(r"NEMA17|LDO", p): return "black"
    if re.search(r"SHCS|BHCS|FHCS|4762|Self ?[Tt]apping|DIN 913", p): return "screw"
    if re.search(r"[Ss]haft(?! Support)|LMUF8L|F695|MR8|Leadscrew 295", p) and r[0] > 120: return "chrome"
    if re.search(r"PTFE|PFTE|Bowden Tube|Filament", p): return "white"
    if r[0] > 180 and r[2] < 140 and r[1] > 130: return "brass"
    if r[0] > 170 and r[1] < 100: return "red"
    if r[2] > r[0] + 40: return "blue"
    if max(r) < 100: return "black"
    return "alu" if min(r) > 200 else "steel"


def nice(p):
    c = [x for x in p.split("/") if not re.fullmatch(r"SOLID|COMPOUND|Body\d*", x)]
    x = re.sub(r"\(.*?\)|\bv\d+(\.\d+)?\b|^\[a\]", "", c[-1] if c else p).replace("_", " ")
    if "Connector Covers" in p: x = "Connector Cover"
    return re.sub(r"\s+", " ", x).strip(" -")


def rule(name, lo, hi):
    """rule of a Legacy part from its name and place"""
    c, s = (lo + hi) / 2, hi - lo
    if "Bed Plate" in name: return {**BED, "y": 1}
    q = {}
    long = 280
    if s[0] > long: q["x"] = W2 + [lo[0], hi[0]]
    elif c[0] < 40: q["x"] = -0.5
    elif c[0] > 300: q["x"] = 0.5
    if s[2] > long: q["z"] = W2 + [lo[2], hi[2]]
    elif c[0] < 40 and c[1] < 200 and not re.search(r"Meanwell|PSU|M4x6", name): q["z"] = -0.5 if c[2] < 262 else 0.5
    elif re.search(r"Meanwell|M4x6", name): q["z"] = 0.5
    elif c[2] < 145: q["z"] = -0.5
    elif c[2] > 320: q["z"] = 0.5
    if s[1] > long: q["y"] = [0, 1, lo[1], hi[1]]
    elif name == "Cable Frame Anchor": q["y"] = round(c[1] / 390, 3)
    elif c[1] > 225: q["y"] = 1
    if "HFSB5" in name and s[1] > long: q["b"] = 2; q["y"] = [0, 1, lo[1], hi[1]]
    if "Corner Cube" in name and c[1] < 0: q["b"] = 1
    return q


def lcd_group(name, lo, hi):
    """the display stands at x > 315, y < 70; its pivot is the slice next to the right post"""
    if not (lo[0] > 315 and hi[1] < 70 and lo[2] > 38 and hi[2] < 180): return None
    if name == "M5x10 BHCS": return "lcdbolt"
    return "lcdpivot" if hi[2] < 61 and lo[2] < 47 else "lcd"


# electronics in the skirt: parts turned to hang under the deck plate (y = -15), boards on 6 mm spacers. A rule with "only" belongs to one of the two places.
PSU, PCB = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
DOWN = (("SSR v1", PSU, (18.5, -40, -90)), ("Meanwell", PSU, (152.5, -70, -77.5)), (r"SKR 1.3|^Electronics/M3x8 SHCS$", PCB, (143.8, -15.2, 184)), ("Raspberry|M2 Self", PCB, (165.5, -14, 28)))
down = []

out = collections.defaultdict(list)
simp = {}


def add(src, d, M0, q0=None):
    for i in d["inst"]:
        M = M0 @ i["M"]; pth = "/".join(x.split("|")[1] for x in i["path"][1:])
        if pth == "Bowden Tube": continue  # drawn by the page, it depends on head and extruder
        grp = None if src == "legacy" else group(src, pth)
        if src != "legacy" and not grp: continue
        for k, s in enumerate(d["protos"][i["proto"]]):
            m = material(src, pth, s["color"] or i["color"])
            board = src == "legacy" and re.match(r"Electronics/(SKR 1.3|Raspberry)", pth) and "CAPC" not in pth  # seen only without the electronics box
            if m is None and not board: continue
            if "Leadscrew 295" in pth: m = "black" if np.sort(np.ptp(s["v"], axis=0))[1] > 30 else "chrome"
            v, f = s["v"], s["f"]
            if len(f) > 11000 and "Leadscrew" not in pth and m not in ("primary", "accent"):
                key = (src, i["proto"], k)
                if key not in simp:
                    u, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True)
                    ff = inv.reshape(-1)[f]; ff = ff[(ff[:, 0] != ff[:, 1]) & (ff[:, 1] != ff[:, 2]) & (ff[:, 0] != ff[:, 2])]
                    v2, f2 = fs.simplify(u.astype("f4"), ff.astype("i4"), target_count=6000)
                    simp[key] = (v2[f2].reshape(-1, 3), np.arange(len(f2) * 3).reshape(-1, 3))
                v, f = simp[key]
            if np.linalg.det(M[:3, :3]) < 0: f = f[:, ::-1]
            v = v @ M[:3, :3].T + M[:3, 3]; n = nice(pth); lo, hi = v.min(0), v.max(0)
            if "2510 Axial Fan" in pth and lo[1] > 366: continue  # places for taller hotends
            led = 13 if re.search(r"Logo_Led", pth) else 3 if "Nozzle_Led" in pth else 0
            if led:  # the CAD shows them in the 5015 front, the 4010 front sits further back
                for g, dx in (("dd50", 0), ("dd40", led)): out[(g, m)].append((v - [dx, 0, 0], f, TR_SRC["dd"].get(n, n), q0, m))
                continue
            if src != "legacy":
                out[(grp, m)].append((v, f, TR_SRC.get(src, {}).get(n, n), q0, m)); continue
            g = "m4" if "VORON M4" in pth else "stock" if any(x in pth for x in STOCK) else lcd_group(n, lo, hi) or "base"
            role = m
            if re.search(r"Front Idler", n) and lo[1] > 380 or re.search(r"XY Joint", n) and lo[1] > 380: role = "accent"
            if g == "base" and lo[2] < 24 and -50 < lo[0] and hi[0] < -33 and 100 < lo[1] < 160: g = "spool"  # moves out when the side panel is on
            if g == "base" and n == "Cable Frame Anchor" and hi[1] > 366: g = "open"  # in the way of a panel clip
            q = {"x": 0.5, "z": -0.5} if g.startswith("lcd") else rule(n, lo, hi)
            if pth.startswith("Electronics/"):
                q["only"] = "back"
                for pat, R, t in DOWN:
                    if re.search(pat, pth):
                        k2 = "pcb" if board and re.search("[Bb]oard$", pth.replace("/SOLID", "")) else material("", "", s["color"] or i["color"]) if board else m
                        down.append((k2, v @ np.array(R, float).T + t, f, "Anakart parçası" if board else n, {}, k2)); break
                if "Inlet" in pth: down.append((m, v @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T + [0, -217.45, 267], f, n, {"x": -0.5, "b": 1}, role))
            if m is None: continue
            out[(g, m)].append((v, f, n, q, role))
            if "HFSB5" in n and hi[1] < 1:  # second row and seam cover that turn the base into 2040
                out[("b40", m)].append((v - [0, 20, 0], f, n, q, role))
                a, b = lo.copy(), hi.copy(); a[1], b[1] = -23, -17
                c = np.array([[(a, b)[x >> j & 1][j] for j in range(3)] for x in range(8)])
                t = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]])
                out[("b40", m)].append((c[t].reshape(-1, 3), np.arange(36).reshape(-1, 3), n, q, role))


add("legacy", load("legacy.pkl"), np.eye(4))
HEAD = {"y": 1}
for src, M0, q0 in (("ab", AB, HEAD), ("sb", SB, HEAD), ("dd", DD, HEAD), ("jp", JP, {"x": -0.5, "y": 1}), ("nw", NW, {"x": -0.5, "y": 1, "z": -0.5})):
    add(src, load(src + ".pkl"), M0, q0)


def box(a, b):
    c = np.array([[(a, b)[x >> j & 1][j] for j in range(3)] for x in range(8)], float)
    t = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]])
    return c[t].reshape(-1, 3)


def enclosure(d):
    """Voron has no enclosure for the Legacy: doors, hinges, handles and clips of the Trident on this frame, plus plain sheets and a hood for the toolhead"""
    TRI = A([[0, -1, 0, 345], [0, 0, 1, 500], [-1, 0, 0, 35], [0, 0, 0, 1]])  # same 410 x 410 footprint, 90 mm taller
    side = lambda v, mid: 0.5 if v - mid > 90 else -0.5 if v - mid < -90 else 0
    names = {"Corner Clip 6mm": "Panel köşe klipsi", "Midspan Clip 6mm": "Panel ara klipsi", "Door Hinge X6": "Kapı menteşesi", "Door Handle A": "Kapı kolu A", "Door Handle B": "Kapı kolu B", "Door Latch Top": "Kapı mandalı, üst"}
    late = []
    for i in d["inst"]:
        p = "/".join(x.split("|")[1] for x in i["path"][1:])
        if not re.search(r"Clip 6mm|Door Hinge|Door_Hinge|Door Handle|Door Latch Top", p) or re.search(r"Top Panel|VHB|Heat Set|T-[Nn]ut|Square Washer", p): continue
        for s in d["protos"][i["proto"]]:
            M = TRI @ i["M"]; v = s["v"] @ M[:3, :3].T + M[:3, 3]; c = (v.min(0) + v.max(0)) / 2
            door = "Front Door" in p
            y = 1 if c[1] > 400 else 0 if c[1] < 60 else 0.5
            dy = {1: -150 if door or "Latch" in p else -90, 0: 86 if door else 0, 0.5: -32 if door else -45}[y]  # the front extrusion is 60 mm below the others
            if "Rear Panel" in p and c[2] < 60 and y == 0.5: dy = -60  # between two cable anchors
            m = "steel" if "Magnet" in p else "screw" if re.search(r"SHCS|BHCS|FHCS", p) else "primary"
            q = {"x": side(c[0], 150), "y": y, "z": side(c[2], 230), **({"b": 1} if y == 0 and not door else {})}
            e = (v + [0, dy, 0], s["f"], names.get(nice(p), ""), {k: x for k, x in q.items() if x}, m)
            if "Rear Panel" in p and c[2] < 260 and y == 0: late.append((*e[:3], {**e[3], "only": "down"}, m)); continue  # the electronics box is there
            out[("enc", m)].append(e)
    def sheet(m, name, a, b, q): v = box(a, b); out[("enc", m)].append((v, np.arange(len(v)).reshape(-1, 3), name, q, m))
    H = 540  # inside height of the hood, room for every toolhead and its tube
    X, Z = {"x": W2 + [-41, 341]}, {"z": W2 + [39, 421]}
    for z, k in ((19, -0.5), (438, 0.5)): sheet("glass", "", (-41, -6, z), (341, 376, z + 3), {**X, "y": [0, 1, -6, 376], "z": k, "b": 2})
    for a, b, q in ((39, 229.8, [-0.5, 0]), (230.2, 421, [0, 0.5])): sheet("glass", "", (355, 80, a), (358, 316, b), {"x": 0.5, "y": [0, 1, 80, 316], "z": q + [a, b]})
    sheet("black", "Taban paneli", (-33, -15, 46), (333, -11, 414), {"x": W2 + [-33, 333], "z": W2 + [46, 414], "only": "back"})  # the deck plate of the other place is always there
    # back: above the electronics box on the right, down to the power supply on the left
    qb = {"x": -0.5, "y": [[8, 0], [126, 0], [376, 1]], "z": [[44, -0.5], [230, -0.5], [421, 0.5]], "only": "back"}
    v = np.vstack([box((-62, 126, 44), (-58, 376, 230)), box((-62, 8, 230), (-58, 126, 421)), box((-62, 126, 230), (-58, 376, 421))])
    out[("enc", "black")].append((v, np.arange(len(v)).reshape(-1, 3), "Arka panel", qb, "black"))
    sheet("black", "Arka panel", (-62, 8, 44), (-58, 376, 421), {"x": -0.5, "y": [0, 1, 8, 376], "z": W2 + [44, 421], "only": "down"})
    for z, k in ((21.5, -0.5), (435.5, 0.5)): sheet("glass", "", (-58, 390, z), (358, H, z + 3), {"x": W2 + [-58, 358], "y": 1, "z": k})
    for x, y, k in ((-58.5, 390, -0.5), (355.5, 330, 0.5)): sheet("glass", "", (x, y, 24.5), (x + 3, H, 435.5), {"x": k, "y": 1, "z": W2 + [24.5, 435.5]})
    sheet("glass", "", (-58.5, H, 21.5), (358.5, H + 3, 438.5), {"x": W2 + [-58.5, 358.5], "y": 1, "z": W2 + [21.5, 438.5]})
    for x, ax, xn in ((-61.5, -1, "arka"), (361.5, 1, "ön")):  # plain angles that hold the hood together
        for z, az, zn in ((18.5, -1, "sağ"), (441.5, 1, "sol")):
            f = lambda dx, dz: box(np.minimum((x, 390, z), (x - ax * dx, H + 6, z - az * dz)), np.maximum((x, 390, z), (x - ax * dx, H + 6, z - az * dz)))
            v = np.vstack([f(20, 3), f(3, 20)])
            out[("enc", "primary")].append((v, np.arange(len(v)).reshape(-1, 3), f"Başlık köşesi {xn}, {zn}", {"x": ax / 2, "y": 1, "z": az / 2}, "primary"))
        sheet("primary", f"Başlık çerçevesi, {xn}", (min(x, x - ax * 15), H + 3, 18.5), (max(x, x - ax * 15), H + 6, 441.5), {"x": ax / 2, "y": 1, "z": W2 + [18.5, 441.5]})
    for z, az, zn in ((18.5, -1, "sağ"), (441.5, 1, "sol")):
        sheet("primary", f"Başlık çerçevesi, {zn}", (-46.5, H + 3, min(z, z - az * 15)), (346.5, H + 6, max(z, z - az * 15)), {"x": W2 + [-46.5, 346.5], "y": 1, "z": az / 2})
    for e in late: out[("enc", e[4])].append(e)


enclosure(load("tri.pkl"))
skirt = load("skirt.pkl")
seq = lambda v: np.arange(len(v)).reshape(-1, 3)
for p in skirt["parts"]:
    n = np.array(p["side"], float); r = np.cross(-n, [0, 1, 0]) * p["end"]
    share = (n + r) / 2
    q = {k: float(share[i]) for k, i in (("x", 0), ("z", 2)) if share[i]}
    if p["name"] == "Etek arka, orta": q["only"] = "back"
    if p["name"] == "Etek arka, elektrik girişi": q["only"] = "down"; socket = p["v"]
    out[("skirt", p["role"])].append((p["v"], seq(p["v"]), p["name"], {**q, "b": 1}, p["role"]))

near = socket[(abs(socket[:, 1] + 53) < 15.2) & (abs(socket[:, 2] - 230) < 24)]  # edge of the opening for the power inlet
for m, v, f, n, q, role in down:
    if "x" in q: v = v + [near[:, 0].min() + 58, 0, 0]  # its flange rests on the skirt
    out[("base", m)].append((v, f, n, {**q, "only": "down"}, role))
    if re.search(r"M3x8 SHCS|M2 Self", n):
        (x, _, z), a = (v.min(0) + v.max(0)) / 2, np.arange(24) * np.pi / 12
        r = lambda k, y: np.stack([x + 3 * np.cos(a + k * np.pi / 12), np.full(24, float(y)), z + 3 * np.sin(a + k * np.pi / 12)], 1)
        c = np.stack([r(0, -15), r(1, -15), r(0, -21), r(1, -15), r(1, -21), r(0, -21)], 1).reshape(-1, 3)
        out[("base", "primary")].append((c, seq(c), "Kart ara parçası", {"only": "down"}, "primary"))
v = box((-33, -15, 46), (333, -11, 414))
out[("base", "black")].append((v, seq(v), "Taban plakası", {"x": W2 + [-33, 333], "z": W2 + [46, 414], "only": "down"}, "black"))

# strips that close the 6 mm slots, one on each side of every 20 x 20 profile, just below its surface
for g, to in (("base", "slot"), ("b40", "slot40")):
    for v, _, _, q, _ in out[(g, "profile")]:
        lo, hi = v.min(0), v.max(0); c, s = (lo + hi) / 2, hi - lo; a = int(s.argmax())
        if s[a] < 30 or max(abs(np.delete(s, a) - 20)) > 0.6: continue  # corner cubes, seam covers
        for i in range(3):
            if i == a: continue
            for d in (-1, 1):
                b = np.full(3, 2.9); b[a] = s[a] / 2 - 0.5; b[i] = 0.9
                m = c.copy(); m[i] += d * 8.9
                t = box(m - b, m + b)
                out[(to, "slot")].append((t, np.arange(len(t)).reshape(-1, 3), "", q, "slot"))

P = {k: np.vstack([x[0] for x in L]) for k, L in out.items()}
segs = [s for p in skirt["panels"] for s in p["seg"]]
lo = np.min([p.min(0) for p in [*P.values(), *segs]], 0); hi = np.max([p.max(0) for p in [*P.values(), *segs]], 0)
sc = (hi - lo) / 65535
blob, meshes, rules = b"", [], []


def store(V, F):
    global blob
    o = len(blob)
    idx = np.diff(F.reshape(-1).astype("<i4"), prepend=0).astype("<i4")
    blob += idx.tobytes() + np.round((V - lo) / sc).astype("<u2").T.tobytes(); blob += b"\0" * (-len(blob) % 4)
    return dict(o=o, nv=len(V), ni=int(F.size))


for (g, m), L in sorted(out.items()):
    n = 0; F, ps = [], []
    for v, f, nm, q, role in L:
        q = {k: (np.round(np.array(y, float), 3).tolist() if isinstance(y, list) else y if isinstance(y, str) else float(y)) for k, y in q.items()}
        if q not in rules: rules.append(q)
        if ACCENT.search(nm) and role == "primary": role = "accent"
        F.append(f + n); ps.append([n, len(f), rules.index(q)] + ([TR.get(nm, nm)] + ([role] if role != m else []) if m in PAINT else [])); n += len(v)
    F, V = np.vstack(F), P[(g, m)]
    a, b, c = (V[F[:, i]] for i in range(3)); keep = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-5; F = F[keep]
    t = 0
    for p in ps: k = int(keep[t:t + p[1]].sum()); t += p[1]; p[1] = k
    meshes.append(dict(g=g, m=m, **store(V, F), p=ps))
    print(g, m, len(L), "parts", len(F), "triangles")
panels = [dict(names=[[*p_["side"], p_["end"], p_["name"]] for p_ in p["names"]], body=p["body"], length=p["length"], seg=[store(s, seq(s)) for s in p["seg"]]) for p in skirt["panels"]]
os.makedirs(OUT, exist_ok=True)
z = gzip.compress(blob, 9, mtime=0)
open(os.path.join(OUT, "model.bin.gz"), "wb").write(z)
json.dump(dict(lo=lo.tolist(), sc=sc.tolist(), rules=rules, meshes=meshes, panels=panels), open(os.path.join(OUT, "model.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(rules), "rules", round(len(z) / 1e6, 1), "MB")
