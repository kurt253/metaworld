"""
generate_rrn.py  –  Exporteert de rijksregisternummers uit metawereld_bevolking.json
Gebruik : python src/generate_rrn.py
Uitvoer : rrn_lijst.csv (root van het project)

De RRN's zijn identiek aan die in de JSON omdat ze rechtstreeks uit hetzelfde
bestand worden gelezen, zonder herberekening.
"""

import csv
import json
import os

# ── Paden ─────────────────────────────────────────────────────────────────────
_ROOT      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CFG_PAD   = os.path.join(_ROOT, "config.json")
_JSON_PAD  = None   # wordt bepaald via config.json
_OUTPUT    = os.path.join(_ROOT, "rrn_lijst.csv")

with open(_CFG_PAD, encoding="utf-8") as f:
    _CFG = json.load(f)

_JSON_PAD = os.path.join(_ROOT, _CFG["instellingen"]["output_file"])


# ── Validatie checksum ────────────────────────────────────────────────────────
def _geldig_rrn(rrn: str) -> bool:
    """Controleert of het RRN een correcte checksum heeft (wet 8 aug 1983)."""
    if len(rrn) != 11 or not rrn.isdigit():
        return False
    b9 = rrn[:9]
    cc = int(rrn[9:])
    for prefix in ("", "2"):
        rem = int(prefix + b9) % 97
        if (97 - rem if rem else 97) == cc:
            return True
    return False


# ── Hoofdprogramma ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not os.path.exists(_JSON_PAD):
        raise FileNotFoundError(
            f"JSON-bestand niet gevonden: {_JSON_PAD}\n"
            "Voer eerst 'python src/metawereld_generator.py' uit."
        )

    print(f"Lees {_JSON_PAD} …")
    with open(_JSON_PAD, encoding="utf-8") as f:
        data = json.load(f)

    burgers = data["burgers"]
    print(f"  {len(burgers):,} burgers geladen\n")

    fouten  = 0
    records = []

    for b in burgers:
        rrn = b["rijksregisternummer"]
        if not _geldig_rrn(rrn):
            fouten += 1
        records.append({
            "rrn"          : rrn,
            "geboortedatum": b["geboortedatum"],
            "geslacht"     : b["geslacht"],
            "leeftijd"     : b["leeftijd"] if b["leeftijd"] is not None else "",
        })

    # ── CSV schrijven ──────────────────────────────────────────────────────────
    with open(_OUTPUT, "w", newline="", encoding="utf-8") as csvf:
        writer = csv.DictWriter(csvf, fieldnames=["rrn", "geboortedatum", "geslacht", "leeftijd"])
        writer.writeheader()
        writer.writerows(records)

    # ── Samenvatting ───────────────────────────────────────────────────────────
    mannen  = sum(1 for r in records if r["geslacht"] == "M")
    vrouwen = sum(1 for r in records if r["geslacht"] == "F")

    print(f"✓ {len(records):,} RRN's opgeslagen in: {_OUTPUT}")
    if fouten:
        print(f"  ⚠  {fouten} RRN's slagen niet de checksumvalidatie")
    print(f"\nSamenvatting:")
    print(f"  Mannen   : {mannen:>10,}  ({mannen  / len(records) * 100:.1f} %)")
    print(f"  Vrouwen  : {vrouwen:>10,}  ({vrouwen / len(records) * 100:.1f} %)")
