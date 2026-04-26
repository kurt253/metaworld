"""
metawereld_generator.py  –  zie docstring in het bestand
Aangemaakt: 2026-04-23
Gebruik: python metawereld_generator.py
Configuratie: config.json (zelfde map)
"""

import json, random, math, os
from datetime import date, timedelta
from collections import defaultdict

# ── CONFIG LADEN ──────────────────────────────────────────────────────────────
_ROOT_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG_PATH = os.path.join(_ROOT_DIR, "config.json")
with open(_CONFIG_PATH, encoding="utf-8") as _f:
    _CFG = json.load(_f)

_inst               = _CFG["instellingen"]
TOTAAL_PERSONEN     = _inst["totaal_personen"]
AANTAL_GENERATIES   = _inst["aantal_generaties"]
SEED                = _inst["seed"]
AANMAAKDATUM        = _inst.get("aanmaakdatum")
OUTPUT_FILE         = os.path.join(_ROOT_DIR, _inst["output_file"])

def _laad(relatief_pad):
    with open(os.path.join(_ROOT_DIR, relatief_pad), encoding="utf-8") as _fh:
        return json.load(_fh)

_best        = _CFG["bestanden"]
VOORNAMEN_M  = _laad(_best["voornamen_m"])
VOORNAMEN_F  = _laad(_best["voornamen_f"])
FAMILIENAMEN = _laad(_best["familienamen"])
STRATEN      = _laad(_best["straten"])
GEMEENTEN    = [(g["postcode"], g["naam"]) for g in _laad(_best["gemeenten"])]

BRONNEN = _CFG["bronnen"]

if SEED is not None:
    random.seed(SEED)

TODAY = date.fromisoformat(AANMAAKDATUM) if AANMAAKDATUM else date.today()

# ── 1. LEEFTIJDSPYRAMIDE  (Statbel 1 jan 2025) ───────────────────────────────
PYRAMID_RAW = [
    (r["min"], r["max"], r["mannen"], r["vrouwen"])
    for r in _CFG["leeftijdspyramide"]
]
_m_weights = [r[2] for r in PYRAMID_RAW]
_f_weights = [r[3] for r in PYRAMID_RAW]
FRAC_MALE  = sum(_m_weights) / (sum(_m_weights) + sum(_f_weights))

def sample_age(gender):
    weights = _m_weights if gender == "M" else _f_weights
    band = random.choices(PYRAMID_RAW, weights=weights, k=1)[0]
    return random.randint(band[0], band[1])

# ── 2. STERFTEKANSEN ──────────────────────────────────────────────────────────
MORTALITY = [
    (r["min_leeftijd"], r["max_leeftijd"], r["kans"])
    for r in _CFG["sterftekansen"]
]

def is_deceased(age):
    for lo, hi, p in MORTALITY:
        if lo <= age <= hi:
            return random.random() < p
    return False

# ── 3. BURGERLIJKE STAAT ──────────────────────────────────────────────────────
_BS_LEVEND   = _CFG["burgerlijkeStaat"]["levend"]
_BS_OVERLEDEN = _CFG["burgerlijkeStaat"]["overleden"]

def burgerlijke_staat(age, deceased):
    if age < 18:
        return "ongehuwd"
    if deceased:
        return random.choices(_BS_OVERLEDEN["opties"], _BS_OVERLEDEN["gewichten"])[0]
    for band in _BS_LEVEND:
        if age <= band["max_leeftijd"]:
            return random.choices(band["opties"], band["gewichten"])[0]
    return "ongehuwd"

# ── 4. ADRESSEN ───────────────────────────────────────────────────────────────
GEBOORTEPLAATSEN = [g[1] for g in GEMEENTEN] + [
    # Europa (buiten België)
    "Amsterdam", "Parijs", "Londen", "Berlijn", "Madrid",
    # Buiten Europa
    "Kinshasa", "Casablanca", "New York", "Nairobi", "Montréal",
]

def random_adres():
    pc, gem = random.choice(GEMEENTEN)
    bus = f" bus {random.randint(1,9)}" if random.random() < 0.12 else ""
    return {"straat": f"{random.choice(STRATEN)} {random.randint(1,250)}{bus}",
            "postcode": pc, "gemeente": gem}

# ── 5. RIJKSREGISTERNUMMER ────────────────────────────────────────────────────
_rrn_seq  = defaultdict(lambda: None)
_used_rrn = set()

def maak_rrn(dob, gender):
    is_female = gender == "F"
    for attempt in range(600):
        d   = dob - timedelta(days=attempt // 10 * 5)
        key = (d, gender)
        if _rrn_seq[key] is None:
            _rrn_seq[key] = 998 if is_female else 997
        else:
            _rrn_seq[key] -= 2
        seq = _rrn_seq[key]
        if seq < 2:
            _rrn_seq[key] = None
            continue
        b9  = f"{d.year%100:02d}{d.month:02d}{d.day:02d}{seq:03d}"
        n   = int(("2" if d.year >= 2000 else "") + b9)
        rem = n % 97; cc = 97 - rem if rem else 97
        rrn = f"{b9}{cc:02d}"
        if rrn not in _used_rrn:
            _used_rrn.add(rrn); return rrn
    raise RuntimeError(f"Kon geen uniek RRN genereren voor {dob} {gender}")

# ── 6. PERSOON AANMAKEN ───────────────────────────────────────────────────────
_gezin_teller = 0

def nieuw_gezin_id():
    global _gezin_teller; _gezin_teller += 1; return f"GEZ{_gezin_teller:05d}"

def maak_persoon(leeftijd_min, leeftijd_max, gender=None, familienaam=None,
                 adres=None, gezin_id=None, gezins_positie=None):
    g    = gender or ("M" if random.random() < FRAC_MALE else "F")
    age  = random.randint(leeftijd_min, max(leeftijd_min, leeftijd_max))
    dob  = max(TODAY - timedelta(days=age * 365 + random.randint(0, 364)), date(1900, 1, 1))
    fname = random.choice(VOORNAMEN_M if g == "M" else VOORNAMEN_F)
    lname = familienaam or random.choice(FAMILIENAMEN)
    rrn   = maak_rrn(dob, g)
    dead  = is_deceased(age)
    _max_days = (TODAY - dob).days
    dd   = str(TODAY - timedelta(days=random.randint(0, _max_days))) if dead else None
    dp   = random.choice(GEBOORTEPLAATSEN) if dead else None
    bs   = burgerlijke_staat(age, dead)
    return {
        "rijksregisternummer": rrn,                              # IT 000
        "voornaam"           : fname,                            # IT 010
        "familienaam"        : lname,                            # IT 010
        "geslacht"           : g,                                # IT 004
        "geboorteplaats"     : random.choice(GEBOORTEPLAATSEN),  # IT 100
        "geboortedatum"      : str(dob),                         # IT 101
        "adres"              : adres or random_adres(),          # IT 020/001
        "overleden"          : dead,                             # IT 150
        "overlijdensdatum"   : dd,                               # IT 150
        "overlijdensplaats"  : dp,                               # IT 150
        "burgerlijkeStaat"   : bs,                               # IT 120/123
        "partner_rrn"        : None,                             # IT 121
        "ouder1_rrn"         : None,                             # IT 110
        "ouder2_rrn"         : None,                             # IT 110
        "kinderen_rrn"       : [],                               # IT 114
        "gezin_id"           : gezin_id,                         # IT 140
        "gezinsPositie"      : gezins_positie,                   # IT 141
        "leeftijd"           : age if not dead else None,
    }

# ── 7. GEZINSSTRUCTUREN ───────────────────────────────────────────────────────
def _min_kind_leeftijd_moeder(moeder):
    """Minimumleeftijd van een kind zodat het vóór het overlijden van de moeder geboren is."""
    if not moeder.get("overleden") or not moeder.get("overlijdensdatum"):
        return 0
    dood = date.fromisoformat(moeder["overlijdensdatum"])
    return max(0, math.ceil((TODAY - dood).days / 365))

def koppel_linken(p1, p2, bs):
    p1["partner_rrn"] = p2["rijksregisternummer"]; p2["partner_rrn"] = p1["rijksregisternummer"]
    p1["burgerlijkeStaat"] = bs; p2["burgerlijkeStaat"] = bs

def kind_linken(kind, o1, o2):
    kind["ouder1_rrn"] = o1["rijksregisternummer"]; o1["kinderen_rrn"].append(kind["rijksregisternummer"])
    if o2: kind["ouder2_rrn"] = o2["rijksregisternummer"]; o2["kinderen_rrn"].append(kind["rijksregisternummer"])

def bouw_3gen(lname, gen):
    adrgp = random_adres(); gid1 = nieuw_gezin_id()
    gp_age = random.randint(60, 88); gm_age = max(55, min(90, gp_age + random.randint(-3, 4)))
    gp = maak_persoon(gp_age, gp_age, "M", lname, adrgp, gid1, "referentiepersoon")
    gm = maak_persoon(gm_age, gm_age, "F", lname, adrgp, gid1, "partner")
    if random.random() < 0.8: koppel_linken(gp, gm, "gehuwd")
    else: gp["burgerlijkeStaat"] = "verweduwd"; gm["burgerlijkeStaat"] = "verweduwd"
    gen.extend([gp, gm])
    if AANTAL_GENERATIES < 2: return
    adrp = random_adres(); gid2 = nieuw_gezin_id()
    p1_age = random.randint(30, 55); p2_age = max(25, min(58, p1_age + random.randint(-3, 5)))
    g1, g2 = ("M", "F") if random.random() < .5 else ("F", "M")
    p1 = maak_persoon(p1_age, p1_age, g1, lname, adrp, gid2, "referentiepersoon")
    p2 = maak_persoon(p2_age, p2_age, g2, random.choice(FAMILIENAMEN), adrp, gid2, "partner")
    koppel_linken(p1, p2, "gehuwd"); kind_linken(p1, gp, gm); gen.extend([p1, p2])
    if AANTAL_GENERATIES < 3: return
    moeder = p1 if g1 == "F" else p2
    moeder_age = p1_age if g1 == "F" else p2_age
    min_ka = _min_kind_leeftijd_moeder(moeder)
    max_ka = max(0, min(moeder_age - 16, 25))
    n_kids = random.choices([0, 1, 2, 3], [10, 30, 40, 20])[0]
    for _ in range(n_kids):
        if min_ka > max_ka: break
        ka = random.randint(min_ka, max_ka)
        k  = maak_persoon(ka, ka, None, lname, adrp, gid2, "kind"); kind_linken(k, p1, p2); gen.append(k)

def bouw_2gen(lname, gen):
    adres = random_adres(); gid = nieuw_gezin_id()
    g1, g2 = ("M", "F") if random.random() < .5 else ("F", "M")
    p1_age = random.randint(25, 55); p2_age = max(18, min(60, p1_age + random.randint(-3, 5)))
    p1 = maak_persoon(p1_age, p1_age, g1, lname, adres, gid, "referentiepersoon")
    p2 = maak_persoon(p2_age, p2_age, g2,
                      random.choice(FAMILIENAMEN) if random.random() < .5 else lname, adres, gid, "partner")
    koppel_linken(p1, p2, random.choices(["gehuwd", "wettelijk samenwonend"], [2, 1])[0])
    gen.extend([p1, p2])
    moeder = p1 if g1 == "F" else p2
    moeder_age = p1_age if g1 == "F" else p2_age
    min_ka = _min_kind_leeftijd_moeder(moeder)
    max_ka = max(0, min(moeder_age - 16, 30))
    n_kids = random.choices([0, 1, 2, 3, 4], [15, 25, 35, 18, 7])[0]
    for _ in range(n_kids):
        if min_ka > max_ka: break
        ka = random.randint(min_ka, max_ka)
        k  = maak_persoon(ka, ka, None, lname, adres, gid, "kind"); kind_linken(k, p1, p2); gen.append(k)

def bouw_eenouder(gen):
    adres = random_adres(); gid = nieuw_gezin_id(); lname = random.choice(FAMILIENAMEN)
    g = "F" if random.random() < .75 else "M"; p_age = random.randint(22, 55)
    parent = maak_persoon(p_age, p_age, g, lname, adres, gid, "referentiepersoon")
    parent["burgerlijkeStaat"] = random.choices(["gescheiden", "ongehuwd", "verweduwd"], [50, 30, 20])[0]
    gen.append(parent)
    min_ka = _min_kind_leeftijd_moeder(parent) if g == "F" else 0
    max_ka = max(0, min(p_age - 16, 20))
    for _ in range(random.choices([1, 2, 3], [50, 35, 15])[0]):
        if min_ka > max_ka: break
        ka = random.randint(min_ka, max_ka)
        k  = maak_persoon(ka, ka, None, lname, adres, gid, "kind"); kind_linken(k, parent, None); gen.append(k)

def bouw_samengesteld(gen):
    adres = random_adres(); gid = nieuw_gezin_id()
    ln1, ln2 = random.choice(FAMILIENAMEN), random.choice(FAMILIENAMEN)
    g1, g2   = ("M", "F") if random.random() < .5 else ("F", "M")
    a1 = random.randint(28, 52); a2 = max(25, min(55, a1 + random.randint(-4, 5)))
    p1 = maak_persoon(a1, a1, g1, ln1, adres, gid, "referentiepersoon")
    p2 = maak_persoon(a2, a2, g2, ln2, adres, gid, "partner")
    koppel_linken(p1, p2, random.choices(["gehuwd", "wettelijk samenwonend"], [2, 1])[0]); gen.extend([p1, p2])
    moeder1 = p1 if g1 == "F" else None
    min_ka1 = _min_kind_leeftijd_moeder(moeder1) if moeder1 else 3
    max_ka1 = max(3, min(a1 - 16, 22))
    for _ in range(random.randint(1, 2)):
        if min_ka1 > max_ka1: break
        ka = random.randint(min_ka1, max_ka1)
        k  = maak_persoon(ka, ka, None, ln1, adres, gid, "stiefkind"); kind_linken(k, p1, None); gen.append(k)
    moeder2 = p2 if g2 == "F" else None
    min_ka2 = _min_kind_leeftijd_moeder(moeder2) if moeder2 else 3
    max_ka2 = max(3, min(a2 - 16, 22))
    for _ in range(random.randint(0, 2)):
        if min_ka2 > max_ka2: break
        ka = random.randint(min_ka2, max_ka2)
        k  = maak_persoon(ka, ka, None, ln2, adres, gid, "stiefkind"); kind_linken(k, p2, None); gen.append(k)

def bouw_koppel(gen):
    adres = random_adres(); gid = nieuw_gezin_id(); lname = random.choice(FAMILIENAMEN)
    a1 = random.randint(22, 85); a2 = max(18, min(90, a1 + random.randint(-4, 5)))
    g1, g2 = ("M", "F") if random.random() < .5 else ("F", "M")
    p1 = maak_persoon(a1, a1, g1, lname, adres, gid, "referentiepersoon")
    p2 = maak_persoon(a2, a2, g2, random.choice(FAMILIENAMEN), adres, gid, "partner")
    koppel_linken(p1, p2, random.choices(["gehuwd", "gehuwd", "wettelijk samenwonend"], [2, 2, 1])[0])
    gen.extend([p1, p2])

def bouw_alleenstaande(gen):
    g = "M" if random.random() < FRAC_MALE else "F"; age = sample_age(g)
    gen.append(maak_persoon(age, age, g))

# ── 8. HOOFDGENERATOR ─────────────────────────────────────────────────────────
def genereer_bevolking(n):
    alle = []
    gt      = _CFG["gezinstypen"]
    namen   = [t["type"]    for t in gt]
    gewichten = [t["gewicht"] for t in gt]
    while len(alle) < n:
        t     = random.choices(namen, weights=gewichten, k=1)[0]
        lname = random.choice(FAMILIENAMEN)
        if   t == "3gen"        : bouw_3gen(lname, alle)
        elif t == "2gen"        : bouw_2gen(lname, alle)
        elif t == "eenouder"    : bouw_eenouder(alle)
        elif t == "samengesteld": bouw_samengesteld(alle)
        elif t == "koppel"      : bouw_koppel(alle)
        else                    : bouw_alleenstaande(alle)
    alle = alle[:n]
    for p in alle:
        if p["partner_rrn"] is None and p["burgerlijkeStaat"] in ("gehuwd", "wettelijk samenwonend"):
            age = p["leeftijd"] or 50
            p["burgerlijkeStaat"] = burgerlijke_staat(age, p["overleden"])
    return alle

# ── 9. STATISTIEKEN ───────────────────────────────────────────────────────────
def statistieken(b):
    ages = [x["leeftijd"] for x in b if x["leeftijd"] is not None]
    bs   = defaultdict(int)
    for x in b: bs[x["burgerlijkeStaat"]] += 1
    gezinnen  = len({x["gezin_id"] for x in b if x["gezin_id"]})
    eenouder  = sum(1 for x in b if x["gezinsPositie"] == "referentiepersoon"
                                 and not x["partner_rrn"] and x["kinderen_rrn"])
    return {
        "totaal"              : len(b),
        "mannen"              : sum(1 for x in b if x["geslacht"] == "M"),
        "vrouwen"             : sum(1 for x in b if x["geslacht"] == "F"),
        "gemiddelde_leeftijd" : round(sum(ages) / len(ages), 1) if ages else 0,
        "minderjarigen_0_17"  : sum(1 for a in ages if a < 18),
        "volwassenen_18_64"   : sum(1 for a in ages if 18 <= a < 65),
        "senioren_65plus"     : sum(1 for a in ages if a >= 65),
        "overledenen"         : sum(1 for x in b if x["overleden"]),
        "met_partner"         : sum(1 for x in b if x["partner_rrn"]),
        "met_kinderen"        : sum(1 for x in b if x["kinderen_rrn"]),
        "met_ouders"          : sum(1 for x in b if x["ouder1_rrn"]),
        "aantal_gezinnen"     : gezinnen,
        "eenoudergezinnen"    : eenouder,
        "burgerlijkeStaat"    : dict(bs),
    }

# ── 10. UITVOEREN ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"Genereer {TOTAAL_PERSONEN} fictieve Belgische burgers ({AANTAL_GENERATIES} generaties)…")
    burgers = genereer_bevolking(TOTAAL_PERSONEN)
    stats   = statistieken(burgers)
    output  = {
        "meta": {
            "beschrijving": (f"Fictieve Belgische bevolking – {TOTAAL_PERSONEN} personen, "
                             f"{AANTAL_GENERATIES} generaties. Leeftijdsverdeling: Statbel 1 jan 2025. "
                             "RRN: wet 8 aug 1983 / KB 8 jan 2006."),
            "bronnen"     : BRONNEN,
            "aangemaakt"  : str(TODAY),
            "parameters"  : {"totaal_personen": TOTAAL_PERSONEN,
                             "aantal_generaties": AANTAL_GENERATIES, "seed": SEED},
            "statistieken": stats,
        },
        "burgers": burgers,
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Opgeslagen: {OUTPUT_FILE}")
    print("\nStatistieken:")
    for k, v in stats.items():
        if isinstance(v, dict):
            print(f"  {k}:")
            for k2, v2 in v.items(): print(f"    {k2:30s}: {v2}")
        else:
            print(f"  {k:35s}: {v}")
