"""
Personen – individueel opzoeken
Gebruik: streamlit run src/Dashboard.py  (verschijnt automatisch als pagina)
"""

import json
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Personen · Metawereld",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.veld-blok  { margin-bottom: 12px; }
.veld-label { font-size: .72rem; font-weight: 600; color: #64748B;
              text-transform: uppercase; letter-spacing: .06em; }
.veld-waarde{ font-size: .95rem; color: #1E293B; font-weight: 500; }
.rrn        { font-family: 'DM Mono', monospace; background: #F1F5F9;
              padding: 2px 8px; border-radius: 5px; font-size: .85rem; color: #475569; }
.fam-kaart  { background: #fff; border: 1px solid #E2E8F0; border-radius: 10px;
              padding: 14px 18px; margin-bottom: 8px;
              box-shadow: 0 1px 2px rgba(0,0,0,.04); }
.fam-naam   { font-size: 1rem; font-weight: 600; color: #1E293B; }
.fam-sub    { font-size: .82rem; color: #64748B; margin-top: 2px; }
.sectie     { font-size: 1.05rem; font-weight: 700; color: #1E293B;
              border-bottom: 2px solid #E2E8F0; padding-bottom: 6px;
              margin: 22px 0 14px; }
</style>
""", unsafe_allow_html=True)

# ── Pad naar root (Metaworld/) ────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent

# ── Data laden ────────────────────────────────────────────────────────────────
@st.cache_data
def laad_data(pad: str):
    with open(pad, encoding="utf-8") as f:
        raw = json.load(f)
    burgers = raw["burgers"]
    index   = {p["rijksregisternummer"]: p for p in burgers}
    namen   = sorted(
        [(f"{p['familienaam']} {p['voornaam']}", p["rijksregisternummer"]) for p in burgers],
        key=lambda x: x[0].lower(),
    )
    return index, namen

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 👤 Persoon opzoeken")
    st.markdown("---")

    json_pad = st.text_input("JSON-bestand", value=str(ROOT / "metawereld_bevolking.json"))
    if not Path(json_pad).exists():
        st.error("Bestand niet gevonden.")
        st.stop()

    rrn_index, namen_lijst = laad_data(json_pad)
    st.caption(f"{len(rrn_index):,} burgers geladen")
    st.markdown("---")

    zoekterm = st.text_input("Zoek op naam of RRN", placeholder="bijv. Janssen Emma")

    if zoekterm.strip():
        term = zoekterm.strip().lower()
        gefilterd = [(n, r) for n, r in namen_lijst if term in n.lower() or term in r]
    else:
        gefilterd = namen_lijst

    if not gefilterd:
        st.warning("Geen resultaten gevonden.")
        st.stop()

    MAX = 100
    namen_opties = [n for n, _ in gefilterd[:MAX]]
    rrn_opties   = [r for _, r in gefilterd[:MAX]]
    if len(gefilterd) > MAX:
        st.caption(f"{len(gefilterd):,} resultaten — eerste {MAX} getoond")

    keuze_idx = st.selectbox(
        "Selecteer persoon",
        range(len(namen_opties)),
        format_func=lambda i: namen_opties[i],
    )
    huidig_rrn = rrn_opties[keuze_idx]

# ── Persoon ophalen ───────────────────────────────────────────────────────────
p = rrn_index.get(huidig_rrn)
if not p:
    st.error("Persoon niet gevonden.")
    st.stop()

# ── Hulpfuncties ──────────────────────────────────────────────────────────────
def veld(label, waarde):
    w = waarde if waarde not in (None, "", []) else "—"
    return (f'<div class="veld-blok">'
            f'<div class="veld-label">{label}</div>'
            f'<div class="veld-waarde">{w}</div>'
            f'</div>')

def familie_kaart(rrn, relatie):
    q = rrn_index.get(rrn)
    if not q:
        return (f'<div class="fam-kaart">'
                f'<span class="veld-label">{relatie}</span><br>'
                f'<span class="fam-naam" style="color:#94A3B8">Niet in dataset</span><br>'
                f'<span class="fam-sub"><span class="rrn">{rrn}</span></span>'
                f'</div>')
    kruis   = "† " if q["overleden"] else ""
    leeftijd = f" · {q['leeftijd']} jaar" if q["leeftijd"] else ""
    adr = q.get("adres", {})
    adres_str = f"{adr.get('straat','—')}, {adr.get('postcode','')} {adr.get('gemeente','')}".strip(", ")
    return (f'<div class="fam-kaart">'
            f'<span class="veld-label">{relatie}</span><br>'
            f'<span class="fam-naam">{kruis}{q["voornaam"]} {q["familienaam"]}</span>'
            f'  <span class="rrn">{q["rijksregisternummer"]}</span>{leeftijd}<br>'
            f'<span class="fam-sub">'
            f'{q["burgerlijkeStaat"]} · {q["geboortedatum"]} · {adres_str}'
            f'</span>'
            f'</div>')

# ── Header ────────────────────────────────────────────────────────────────────
kleur  = "#EF4444" if p["overleden"] else "#10B981"
status = "Overleden" if p["overleden"] else "Levend"

st.markdown(
    f'<h1 style="margin-bottom:6px">{p["voornaam"]} {p["familienaam"]}</h1>'
    f'<span class="rrn" style="font-size:.95rem">{p["rijksregisternummer"]}</span>'
    f'&nbsp;&nbsp;<span style="color:{kleur};font-weight:600;font-size:.95rem">{status}</span>',
    unsafe_allow_html=True,
)
st.markdown("---")

# ── Persoonlijke gegevens + Adres ─────────────────────────────────────────────
col_pers, col_adres = st.columns(2)

with col_pers:
    st.markdown('<div class="sectie">Persoonlijke gegevens</div>', unsafe_allow_html=True)
    rij1, rij2 = st.columns(2)
    velden_links = [
        ("Geslacht",         "Man" if p["geslacht"] == "M" else "Vrouw"),
        ("Geboortedatum",    p["geboortedatum"]),
        ("Geboorteplaats",   p["geboorteplaats"]),
        ("Leeftijd",         f"{p['leeftijd']} jaar" if p["leeftijd"] else "—"),
    ]
    velden_rechts = [
        ("Burgerlijke staat", p["burgerlijkeStaat"]),
        ("Gezinspositie",     p.get("gezinsPositie") or "—"),
        ("Gezin ID",          p.get("gezin_id") or "—"),
    ]
    if p["overleden"]:
        velden_rechts += [
            ("Overlijdensdatum",  p.get("overlijdensdatum") or "—"),
            ("Overlijdensplaats", p.get("overlijdensplaats") or "—"),
        ]
    with rij1:
        for lbl, val in velden_links:
            st.markdown(veld(lbl, val), unsafe_allow_html=True)
    with rij2:
        for lbl, val in velden_rechts:
            st.markdown(veld(lbl, val), unsafe_allow_html=True)

with col_adres:
    st.markdown('<div class="sectie">Adres</div>', unsafe_allow_html=True)
    adr = p.get("adres", {})
    st.markdown(
        f'<div class="fam-kaart" style="font-size:1rem;line-height:1.7">'
        f'{adr.get("straat", "—")}<br>'
        f'{adr.get("postcode", "")} {adr.get("gemeente", "")}'
        f'</div>',
        unsafe_allow_html=True,
    )

st.markdown("---")

# ── Familie ───────────────────────────────────────────────────────────────────
st.markdown('<div class="sectie">Familie</div>', unsafe_allow_html=True)

tab_ouders, tab_partner, tab_kinderen = st.tabs([
    "Ouders",
    "Partner",
    f"Kinderen ({len(p['kinderen_rrn'])})",
])

with tab_ouders:
    if p["ouder1_rrn"] or p["ouder2_rrn"]:
        if p["ouder1_rrn"]:
            st.markdown(familie_kaart(p["ouder1_rrn"], "Ouder 1"), unsafe_allow_html=True)
        if p["ouder2_rrn"]:
            st.markdown(familie_kaart(p["ouder2_rrn"], "Ouder 2"), unsafe_allow_html=True)
    else:
        st.info("Geen ouders geregistreerd.")

with tab_partner:
    if p["partner_rrn"]:
        st.markdown(familie_kaart(p["partner_rrn"], "Partner"), unsafe_allow_html=True)
    else:
        st.info("Geen partner geregistreerd.")

with tab_kinderen:
    if p["kinderen_rrn"]:
        for i, kind_rrn in enumerate(p["kinderen_rrn"], 1):
            st.markdown(familie_kaart(kind_rrn, f"Kind {i}"), unsafe_allow_html=True)
    else:
        st.info("Geen kinderen geregistreerd.")
