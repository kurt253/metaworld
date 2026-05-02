"""
createSociety.py  -  Genereert RRN- en BIS-nummers op basis van config.json.

Gebruik  : python scripts/createSociety.py
Uitvoer  : Bevolking/rrn_lijst.json
           Bevolking/bis_lijst.json

config.json wordt telkens opnieuw ingelezen bij elke aanroep van create_society(),
zodat wijzigingen in de config meteen effect hebben zonder herstart.

RRN-formaat  : YYMMDDNNNCC  (wet 8 aug 1983 / KB 8 jan 2006)
BIS-formaat  : YYMMDDNNNCC  maar maand + 20 (geboortedatum gekend)
                              of maand + 40 (geboortedatum ongekend)
Checksum (CC): 97 - (n mod 97)  waarbij n = "2"+b9 als geboortejaar >= 2000.
"""

import hashlib
import json
import os
from collections import defaultdict
from datetime import date, timedelta
from random import Random

# ── Vaste paden (onafhankelijk van config) ────────────────────────────────────
_ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CFG_PAD = os.path.join(_ROOT, "config.json")
_BEV_DIR = os.path.join(_ROOT, "Bevolking")

# ── Globale staat (gevuld door _init_van_config) ──────────────────────────────
SEED         = None
TODAY        = None
TOTAAL_RRN   = None
TOTAAL_BIS   = None
_PYRAMID     = None
_M_GEWICHTEN = None
_V_GEWICHTEN = None
_FRAC_M      = None
_seed_int    = None
_rng         = None
_rrn_seq     = None
_rrn_used    = None
_bis_seq     = None
_bis_used    = None


def _init_van_config() -> None:
    """Leest config.json en initialiseert alle globale staat opnieuw."""
    global SEED, TODAY, TOTAAL_RRN, TOTAAL_BIS
    global _PYRAMID, _M_GEWICHTEN, _V_GEWICHTEN, _FRAC_M
    global _seed_int, _rng
    global _rrn_seq, _rrn_used, _bis_seq, _bis_used

    with open(_CFG_PAD, encoding="utf-8") as f:
        cfg = json.load(f)

    inst       = cfg["instellingen"]
    SEED       = inst["seed"]
    TODAY      = date.fromisoformat(inst["aanmaakdatum"])
    TOTAAL_RRN = inst["totaal_personenRRN"]
    TOTAAL_BIS = inst["totaal_personenBIS"]

    _PYRAMID     = [(r["min"], r["max"], r["mannen"], r["vrouwen"])
                    for r in cfg["leeftijdspyramide"]]
    _M_GEWICHTEN = [r[2] for r in _PYRAMID]
    _V_GEWICHTEN = [r[3] for r in _PYRAMID]
    _FRAC_M      = sum(_M_GEWICHTEN) / (sum(_M_GEWICHTEN) + sum(_V_GEWICHTEN))

    _seed_tekst = f"{SEED}|{TODAY}|{TOTAAL_RRN}|{TOTAAL_BIS}"
    _seed_int   = int(hashlib.sha256(_seed_tekst.encode()).hexdigest(), 16) % (2 ** 31)
    _rng        = Random(_seed_int)

    _rrn_seq  = defaultdict(lambda: None)
    _rrn_used = set()
    _bis_seq  = defaultdict(lambda: None)
    _bis_used = set()


# Initialiseer bij import zodat directe verwijzingen naar de globals werken.
_init_van_config()


# ── Hulpfuncties steekproef ───────────────────────────────────────────────────
def _geslacht() -> str:
    return "M" if _rng.random() < _FRAC_M else "F"


def _leeftijd(g: str) -> int:
    gewichten = _M_GEWICHTEN if g == "M" else _V_GEWICHTEN
    band = _rng.choices(_PYRAMID, weights=gewichten, k=1)[0]
    return _rng.randint(band[0], band[1])


def _geboortedatum(leeftijd: int) -> date:
    offset = _rng.randint(0, 364)
    return max(TODAY - timedelta(days=leeftijd * 365 + offset), date(1900, 1, 1))


# ── Checksum ──────────────────────────────────────────────────────────────────
def _cc(b9: str, jaar: int) -> int:
    prefix = "2" if jaar >= 2000 else ""
    n      = int(prefix + b9)
    rem    = n % 97
    return 97 - rem if rem else 97


# ── RRN-tellers (per datum + geslacht) ───────────────────────────────────────
def _volgend_rrn(dob: date, geslacht: str) -> str:
    is_vrouw = geslacht == "F"
    for poging in range(600):
        d   = dob - timedelta(days=(poging // 10) * 5)
        key = (d, geslacht)
        if _rrn_seq[key] is None:
            _rrn_seq[key] = 998 if is_vrouw else 997
        else:
            _rrn_seq[key] -= 2
        seq = _rrn_seq[key]
        if seq < 2:
            _rrn_seq[key] = None
            continue
        b9  = f"{d.year % 100:02d}{d.month:02d}{d.day:02d}{seq:03d}"
        rrn = f"{b9}{_cc(b9, d.year):02d}"
        if rrn not in _rrn_used:
            _rrn_used.add(rrn)
            return rrn
    raise RuntimeError(f"Geen uniek RRN voor {dob} {geslacht}")


# ── BIS-tellers ───────────────────────────────────────────────────────────────
def _volgend_bis(dob: date, geslacht: str, type_bis: str = "A") -> str:
    """
    type_bis = 'A'  -> maand + 20  (geboortedatum gekend)
    type_bis = 'B'  -> maand + 40  (geboortedatum ongekend)
    """
    is_vrouw   = geslacht == "F"
    maand_plus = 20 if type_bis == "A" else 40
    for poging in range(600):
        d     = dob - timedelta(days=(poging // 10) * 5)
        m_bis = d.month + maand_plus
        key   = (d, geslacht, type_bis)
        if _bis_seq[key] is None:
            _bis_seq[key] = 998 if is_vrouw else 997
        else:
            _bis_seq[key] -= 2
        seq = _bis_seq[key]
        if seq < 2:
            _bis_seq[key] = None
            continue
        b9  = f"{d.year % 100:02d}{m_bis:02d}{d.day:02d}{seq:03d}"
        bis = f"{b9}{_cc(b9, d.year):02d}"
        if bis not in _bis_used:
            _bis_used.add(bis)
            return bis
    raise RuntimeError(f"Geen uniek BIS voor {dob} {geslacht} type={type_bis}")


# ── Lijsten genereren ─────────────────────────────────────────────────────────
def genereer_rrn_lijst(n: int) -> list[dict]:
    resultaat = []
    for _ in range(n):
        g        = _geslacht()
        leeftijd = _leeftijd(g)
        dob      = _geboortedatum(leeftijd)
        rrn      = _volgend_rrn(dob, g)
        resultaat.append({
            "rrn"          : rrn,
            "geboortedatum": str(dob),
            "geslacht"     : g,
            "leeftijd"     : leeftijd,
        })
    return resultaat


def genereer_bis_lijst(n: int) -> list[dict]:
    """Verdeelt 80 % over type A en 20 % over type B."""
    resultaat = []
    for i in range(n):
        g        = _geslacht()
        leeftijd = _leeftijd(g)
        dob      = _geboortedatum(leeftijd)
        type_bis = "A" if i % 5 != 4 else "B"
        bis      = _volgend_bis(dob, g, type_bis)
        resultaat.append({
            "bis"              : bis,
            "geboortedatum"    : str(dob) if type_bis == "A" else None,
            "geslacht"         : g,
            "leeftijd"         : leeftijd,
            "type_bis"         : type_bis,
            "type_omschrijving": ("geboortedatum gekend" if type_bis == "A"
                                  else "geboortedatum ongekend"),
        })
    return resultaat


# ── Relaties: constanten ─────────────────────────────────────────────────────
# (min_leeftijd, max_leeftijd, kans_op_partner, gewichten [gehuwd, ws, fs])
_PARTNER_BANDS = [
    (18,  24, 0.18, [28, 55, 17]),
    (25,  34, 0.48, [63, 30,  7]),
    (35,  49, 0.60, [80, 13,  7]),
    (50,  64, 0.60, [87,  8,  5]),
    (65, 999, 0.53, [91,  5,  4]),
]
_REL_TYPES = ["gehuwd", "wettelijk samenwonend", "feitelijk samenwonend"]


def _partner_kans_en_gewichten(leeftijd: int):
    for lo, hi, kans, gew in _PARTNER_BANDS:
        if lo <= leeftijd <= hi:
            return kans, gew
    return 0.0, [1, 0, 0]


# ── Relaties: partnerschappen ─────────────────────────────────────────────────
def _maak_partnerschappen(personen: list[dict]) -> list[dict]:
    beschikbaar = {p["rrn"]: p for p in personen if p["leeftijd"] >= 18}

    # Index: (geslacht, leeftijd) -> [rrn, ...]  voor snelle kandidaatopzoeking
    idx = {}
    for rrn, p in beschikbaar.items():
        idx.setdefault((p["geslacht"], p["leeftijd"]), []).append(rrn)

    gematcht = set()
    resultaat = []

    volgorde = list(beschikbaar.keys())
    _rng.shuffle(volgorde)

    for rrn1 in volgorde:
        if rrn1 in gematcht:
            continue

        p1   = beschikbaar[rrn1]
        kans, gewichten = _partner_kans_en_gewichten(p1["leeftijd"])

        if _rng.random() > kans:
            continue

        # 95% hetero, 5% zelfde geslacht
        gewenst_g = ("F" if p1["geslacht"] == "M" else "M") \
                    if _rng.random() >= 0.05 else p1["geslacht"]

        lo = max(18, p1["leeftijd"] - 20)
        hi = p1["leeftijd"] + 20

        kandidaten = [
            rrn
            for leeftijd in range(lo, hi + 1)
            for rrn in idx.get((gewenst_g, leeftijd), [])
            if rrn not in gematcht and rrn != rrn1
        ]

        if not kandidaten:
            continue

        rrn2     = _rng.choice(kandidaten)
        p2       = beschikbaar[rrn2]
        rel_type = _rng.choices(_REL_TYPES, weights=gewichten, k=1)[0]

        resultaat.append({
            "type"             : rel_type,
            "persoon1_rrn"     : rrn1,
            "persoon1_geslacht": p1["geslacht"],
            "persoon1_leeftijd": p1["leeftijd"],
            "persoon2_rrn"     : rrn2,
            "persoon2_geslacht": p2["geslacht"],
            "persoon2_leeftijd": p2["leeftijd"],
        })
        gematcht.add(rrn1)
        gematcht.add(rrn2)

    return resultaat


# ── Relaties: ouder-kind banden ───────────────────────────────────────────────
def _maak_ouder_kind_banden(personen: list[dict]) -> list[dict]:
    # Index per geslacht en leeftijd voor snelle opzoeking
    idx_m: dict[int, list] = {}
    idx_v: dict[int, list] = {}
    for p in personen:
        (idx_m if p["geslacht"] == "M" else idx_v) \
            .setdefault(p["leeftijd"], []).append(p)

    kinderen_teller: dict[str, int] = {}
    resultaat = []

    kinderen = [p for p in personen if p["leeftijd"] <= 30]
    _rng.shuffle(kinderen)

    for kind in kinderen:
        ka = kind["leeftijd"]

        moeders = [
            p for age in range(ka + 18, min(ka + 46, 110))
            for p in idx_v.get(age, [])
            if kinderen_teller.get(p["rrn"], 0) < 5
        ]
        vaders = [
            p for age in range(ka + 18, min(ka + 56, 110))
            for p in idx_m.get(age, [])
            if kinderen_teller.get(p["rrn"], 0) < 5
        ]

        if not moeders and not vaders:
            continue

        twee_ouders = _rng.random() < 0.80

        if moeders:
            moeder = _rng.choice(moeders)
            resultaat.append({
                "ouder_rrn"     : moeder["rrn"],
                "ouder_rol"     : "moeder",
                "ouder_leeftijd": moeder["leeftijd"],
                "kind_rrn"      : kind["rrn"],
                "kind_leeftijd" : kind["leeftijd"],
            })
            kinderen_teller[moeder["rrn"]] = kinderen_teller.get(moeder["rrn"], 0) + 1

            if twee_ouders and vaders:
                vader = _rng.choice(vaders)
                resultaat.append({
                    "ouder_rrn"     : vader["rrn"],
                    "ouder_rol"     : "vader",
                    "ouder_leeftijd": vader["leeftijd"],
                    "kind_rrn"      : kind["rrn"],
                    "kind_leeftijd" : kind["leeftijd"],
                })
                kinderen_teller[vader["rrn"]] = kinderen_teller.get(vader["rrn"], 0) + 1

        elif vaders:
            vader = _rng.choice(vaders)
            resultaat.append({
                "ouder_rrn"     : vader["rrn"],
                "ouder_rol"     : "vader",
                "ouder_leeftijd": vader["leeftijd"],
                "kind_rrn"      : kind["rrn"],
                "kind_leeftijd" : kind["leeftijd"],
            })
            kinderen_teller[vader["rrn"]] = kinderen_teller.get(vader["rrn"], 0) + 1

    return resultaat


# ── Relaties: publieke functie ────────────────────────────────────────────────
def maak_relaties(rrn_lijst: list[dict]) -> dict:
    """
    Genereert partner- en ouder-kind relaties op basis van de RRN-lijst.
    Schrijft het resultaat naar Bevolking/relaties.json.
    """
    print("Genereer relaties ...")

    partnerschappen = _maak_partnerschappen(rrn_lijst)
    ouder_kind      = _maak_ouder_kind_banden(rrn_lijst)

    stats = {
        "partnerschappen": {
            "gehuwd"               : sum(1 for r in partnerschappen if r["type"] == "gehuwd"),
            "wettelijk_samenwonend": sum(1 for r in partnerschappen if r["type"] == "wettelijk samenwonend"),
            "feitelijk_samenwonend": sum(1 for r in partnerschappen if r["type"] == "feitelijk samenwonend"),
        },
        "ouder_kind": {
            "moeders": sum(1 for r in ouder_kind if r["ouder_rol"] == "moeder"),
            "vaders" : sum(1 for r in ouder_kind if r["ouder_rol"] == "vader"),
        },
    }

    output = {
        "meta": {
            "aanmaakdatum"             : str(TODAY),
            "seed"                     : SEED,
            "totaal_partnerschappen"   : len(partnerschappen),
            "totaal_ouder_kind_banden" : len(ouder_kind),
            "statistieken"             : stats,
        },
        "partnerschappen"  : partnerschappen,
        "ouder_kind_banden": ouder_kind,
    }

    rel_pad = os.path.join(_BEV_DIR, "relaties.json")
    with open(rel_pad, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"  OK {rel_pad}")
    print(f"    Partnerschappen  : {len(partnerschappen):,}")
    for k, v in stats["partnerschappen"].items():
        print(f"      {k:<28}: {v:,}")
    print(f"    Ouder-kind banden: {len(ouder_kind):,}")
    print(f"      moeders                     : {stats['ouder_kind']['moeders']:,}")
    print(f"      vaders                      : {stats['ouder_kind']['vaders']:,}")

    return output


# ── Samenvatting ──────────────────────────────────────────────────────────────
def _stats(records: list[dict]) -> dict:
    mannen     = sum(1 for r in records if r["geslacht"] == "M")
    leeftijden = [r["leeftijd"] for r in records]
    return {
        "totaal"             : len(records),
        "mannen"             : mannen,
        "vrouwen"            : len(records) - mannen,
        "gemiddelde_leeftijd": round(sum(leeftijden) / len(leeftijden), 1),
        "min_leeftijd"       : min(leeftijden),
        "max_leeftijd"       : max(leeftijden),
    }


# ── Hoofdfunctie ──────────────────────────────────────────────────────────────
def create_society() -> dict:
    """
    Leest config.json, genereert RRN- en BIS-lijsten en schrijft ze naar
    de Bevolking-directory.

    Geeft een dict terug met:
      { "rrn_lijst": [...], "bis_lijst": [...],
        "rrn_stats": {...},  "bis_stats": {...} }
    """
    _init_van_config()   # config.json altijd opnieuw inlezen

    os.makedirs(_BEV_DIR, exist_ok=True)

    print(f"Aanmaakdatum : {TODAY}")
    print(f"Seed         : {SEED}  ->  intern: {_seed_int}")
    print()

    # RRN
    print(f"Genereer {TOTAAL_RRN:,} RRN's ...")
    rrn_lijst = genereer_rrn_lijst(TOTAAL_RRN)
    rrn_stats = _stats(rrn_lijst)

    rrn_pad = os.path.join(_BEV_DIR, "rrn_lijst.json")
    with open(rrn_pad, "w", encoding="utf-8") as f:
        json.dump({"meta": {"aanmaakdatum": str(TODAY), "seed": SEED,
                            "totaal": TOTAAL_RRN, "statistieken": rrn_stats},
                   "rrn_lijst": rrn_lijst},
                  f, ensure_ascii=False, indent=2)
    print(f"  OK {rrn_pad}")
    print(f"    Mannen: {rrn_stats['mannen']:,}  |  Vrouwen: {rrn_stats['vrouwen']:,}")
    print(f"    Gem. leeftijd: {rrn_stats['gemiddelde_leeftijd']}")
    print()

    # BIS
    print(f"Genereer {TOTAAL_BIS:,} BIS-nummers ...")
    bis_lijst = genereer_bis_lijst(TOTAAL_BIS)
    bis_stats = _stats(bis_lijst)
    type_a    = sum(1 for r in bis_lijst if r["type_bis"] == "A")
    type_b    = TOTAAL_BIS - type_a

    bis_pad = os.path.join(_BEV_DIR, "bis_lijst.json")
    with open(bis_pad, "w", encoding="utf-8") as f:
        json.dump({"meta": {"aanmaakdatum": str(TODAY), "seed": SEED,
                            "totaal": TOTAAL_BIS,
                            "type_A_geboortedatum_gekend"  : type_a,
                            "type_B_geboortedatum_ongekend": type_b,
                            "statistieken": bis_stats},
                   "bis_lijst": bis_lijst},
                  f, ensure_ascii=False, indent=2)
    print(f"  OK {bis_pad}")
    print(f"    Type A (geboortedatum gekend)  : {type_a:,}")
    print(f"    Type B (geboortedatum ongekend): {type_b:,}")
    print(f"    Mannen: {bis_stats['mannen']:,}  |  Vrouwen: {bis_stats['vrouwen']:,}")
    print(f"    Gem. leeftijd: {bis_stats['gemiddelde_leeftijd']}")
    print()

    # Relaties
    relaties = maak_relaties(rrn_lijst)

    return {"rrn_lijst": rrn_lijst, "bis_lijst": bis_lijst,
            "rrn_stats": rrn_stats, "bis_stats": bis_stats,
            "relaties" : relaties}


if __name__ == "__main__":
    create_society()
