"""
Personen – individueel opzoeken met stamboom (plotly)
Gebruik: streamlit run src/Dashboard.py
"""

import json
import streamlit as st
import plotly.graph_objects as go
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

ROOT = Path(__file__).resolve().parent.parent.parent

# ── Stamboom constanten ───────────────────────────────────────────────────────
BOX_W = 2.3   # breedte van een persoonsbox (data-eenheden)
BOX_H = 0.72  # hoogte van een persoonsbox
H     = 3.0   # horizontale ruimte tussen middelpunten
V     = 2.8   # verticale ruimte tussen generaties


@st.cache_data
def laad_data(pad: str):
    with open(pad, encoding="utf-8") as f:
        raw = json.load(f)
    burgers = raw["burgers"]
    index = {p["rijksregisternummer"]: p for p in burgers}
    namen = sorted(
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
    kruis    = "† " if q["overleden"] else ""
    leeftijd = f" · {q['leeftijd']} jaar" if q["leeftijd"] else ""
    adr      = q.get("adres", {})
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


# ── Administratieve gegevens ──────────────────────────────────────────────────
col_pers, col_adres = st.columns(2)

with col_pers:
    st.markdown('<div class="sectie">Persoonlijke gegevens</div>', unsafe_allow_html=True)
    rij1, rij2 = st.columns(2)
    velden_links = [
        ("Geslacht",       "Man" if p["geslacht"] == "M" else "Vrouw"),
        ("Geboortedatum",  p["geboortedatum"]),
        ("Geboorteplaats", p["geboorteplaats"]),
        ("Leeftijd",       f"{p['leeftijd']} jaar" if p["leeftijd"] else "—"),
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


# ══════════════════════════════════════════════════════════════════════════════
# STAMBOOM – plotly
# ══════════════════════════════════════════════════════════════════════════════
def _posities(persoon, idx):
    """Bereken X,Y positie per RRN. Elke generatie gecentreerd op X=0."""
    prrn = persoon["rijksregisternummer"]
    prnr = persoon.get("partner_rrn")
    o1   = persoon.get("ouder1_rrn")
    o2   = persoon.get("ouder2_rrn")
    kids = persoon.get("kinderen_rrn", [])

    # niveau → [rrn, ...]  (2=persoon, 3=ouders, 4=grootouders, 1=kinderen, 0=kleinkinderen)
    niveaus = {}

    niveaus[2] = [prrn] + ([prnr] if prnr else [])

    ouders = [r for r in [o1, o2] if r]
    if ouders:
        niveaus[3] = ouders

    gps = []
    for pr in ouders:
        ouder = idx.get(pr)
        if ouder:
            if ouder.get("ouder1_rrn"): gps.append(ouder["ouder1_rrn"])
            if ouder.get("ouder2_rrn"): gps.append(ouder["ouder2_rrn"])
    if gps:
        niveaus[4] = gps

    if kids:
        niveaus[1] = list(kids)

    gks = []
    for kr in kids:
        kind = idx.get(kr)
        if kind:
            gks.extend(kind.get("kinderen_rrn", [])[:3])
    if gks:
        niveaus[0] = gks[:12]

    pos = {}
    for niveau, rrns in niveaus.items():
        n = len(rrns)
        y = niveau * V
        for i, rrn in enumerate(rrns):
            pos[rrn] = ((i - (n - 1) / 2) * H, y)

    return pos


def _node_stijl(rrn, prrn, idx):
    q = idx.get(rrn)
    is_main = rrn == prrn
    if is_main:
        return "#BFDBFE", "#2563EB", 3
    if q and q.get("geslacht") == "M":
        return "#DBEAFE", "#93C5FD", 1.5
    return "#FCE7F3", "#F9A8D4", 1.5


def teken_stamboom(persoon, idx):
    prrn = persoon["rijksregisternummer"]
    prnr = persoon.get("partner_rrn")
    o1   = persoon.get("ouder1_rrn")
    o2   = persoon.get("ouder2_rrn")
    kids = persoon.get("kinderen_rrn", [])

    pos = _posities(persoon, idx)
    if len(pos) <= 1:
        return None

    fig = go.Figure()

    # ── Verbindingslijnen ──
    def lijn(xs, ys, kleur="#94A3B8", dash="solid", dikte=1.5):
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines",
            line=dict(color=kleur, width=dikte, dash=dash),
            showlegend=False, hoverinfo="none",
        ))

    def ouder_kind_lijn(parent_rrn, child_rrn):
        if parent_rrn not in pos or child_rrn not in pos:
            return
        px, py = pos[parent_rrn]
        cx, cy = pos[child_rrn]
        midy = (py - BOX_H / 2 + cy + BOX_H / 2) / 2
        lijn([px, px, cx, cx], [py - BOX_H / 2, midy, midy, cy + BOX_H / 2])

    # Partner (gestippelde roze lijn)
    if prnr and prnr in pos:
        px1, py1 = pos[prrn]
        px2, _   = pos[prnr]
        lijn([px1 + BOX_W / 2, px2 - BOX_W / 2], [py1, py1],
             kleur="#EC4899", dash="dash", dikte=2)

    # Ouders → persoon
    for pr in filter(None, [o1, o2]):
        ouder_kind_lijn(pr, prrn)

    # Grootouders → ouders
    for pr in filter(None, [o1, o2]):
        ouder = idx.get(pr)
        if ouder:
            for gp in filter(None, [ouder.get("ouder1_rrn"), ouder.get("ouder2_rrn")]):
                ouder_kind_lijn(gp, pr)

    # Persoon → kinderen
    for kr in kids:
        ouder_kind_lijn(prrn, kr)

    # Kinderen → kleinkinderen
    for kr in kids:
        kind = idx.get(kr)
        if kind:
            for gkr in kind.get("kinderen_rrn", [])[:3]:
                ouder_kind_lijn(kr, gkr)

    # ── Persoonsboxen ──
    for rrn, (cx, cy) in pos.items():
        q = idx.get(rrn)
        fill, border, bw = _node_stijl(rrn, prrn, idx)
        dead  = q and q.get("overleden", False)
        dash  = "dot" if dead else "solid"

        fig.add_shape(
            type="rect",
            x0=cx - BOX_W / 2, x1=cx + BOX_W / 2,
            y0=cy - BOX_H / 2, y1=cy + BOX_H / 2,
            fillcolor=fill,
            line=dict(color=border, width=bw, dash=dash),
            layer="above",
        )

        if q:
            geb  = (q.get("geboortedatum") or "")[:4]
            od   = (q.get("overlijdensdatum") or "")[:4]
            info = f"✶ {geb}" + (f"  † {od}" if od else "")
            tekst = f"<b>{q['voornaam']} {q['familienaam']}</b><br>{info}"
        else:
            tekst = "<b>Onbekend</b>"

        fig.add_annotation(
            x=cx, y=cy, text=tekst,
            showarrow=False,
            font=dict(size=8, family="Helvetica"),
            align="center",
            xref="x", yref="y",
        )

    # ── Assen en layout ──
    all_x = [v[0] for v in pos.values()]
    all_y = [v[1] for v in pos.values()]
    num_levels = len({round(v[1]) for v in pos.values()})

    fig.update_layout(
        showlegend=False,
        xaxis=dict(visible=False, range=[min(all_x) - BOX_W * 1.2, max(all_x) + BOX_W * 1.2]),
        yaxis=dict(visible=False, range=[min(all_y) - V * 0.55, max(all_y) + V * 0.55]),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=10, r=10, t=10, b=10),
        height=max(320, num_levels * 170 + 60),
    )
    return fig


# ── Stamboom tonen ────────────────────────────────────────────────────────────
st.markdown('<div class="sectie">🌳 Stamboom</div>', unsafe_allow_html=True)

heeft_familie = any([p.get("partner_rrn"), p.get("ouder1_rrn"),
                     p.get("ouder2_rrn"), p.get("kinderen_rrn")])

if heeft_familie:
    fig = teken_stamboom(p, rrn_index)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    # Legenda
    st.markdown(
        "<small>"
        '<span style="background:#BFDBFE;border:3px solid #2563EB;border-radius:3px;padding:1px 6px">'
        "geselecteerde persoon</span>&nbsp;&nbsp;"
        '<span style="background:#DBEAFE;border:1px solid #93C5FD;border-radius:3px;padding:1px 6px">'
        "man</span>&nbsp;&nbsp;"
        '<span style="background:#FCE7F3;border:1px solid #F9A8D4;border-radius:3px;padding:1px 6px">'
        "vrouw</span>&nbsp;&nbsp;"
        '<span style="border:1px dotted #94A3B8;border-radius:3px;padding:1px 6px">'
        "gestippeld kader = overleden</span>&nbsp;&nbsp;"
        '<span style="color:#EC4899">— — —</span>&nbsp;partner'
        "</small>",
        unsafe_allow_html=True,
    )
else:
    st.info("Geen familierelaties geregistreerd voor deze persoon.")

st.markdown("---")


# ── Familie detailkaarten ─────────────────────────────────────────────────────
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
