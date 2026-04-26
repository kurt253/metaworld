"""
dashboard.py  –  Metawereld Bevolkingsdashboard
Gebruik: streamlit run dashboard.py
Vereisten: streamlit, plotly  (pip install streamlit plotly)
"""

import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from collections import defaultdict, Counter
from datetime import date
from pathlib import Path

# ── Paginaconfiguratie ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Metawereld · Bevolkingsdashboard",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Kleurenpalet ──────────────────────────────────────────────────────────────
BLAUW   = "#3B82F6"
ROZE    = "#EC4899"
GROEN   = "#10B981"
ORANJE  = "#F59E0B"
PAARS   = "#8B5CF6"
GRIJS   = "#6B7280"
DONKER  = "#1E293B"
LICHT   = "#F8FAFC"

# ── Stijl injecteren ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.metric-card {
    background: white;
    border-radius: 12px;
    padding: 20px 24px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 1px 3px rgba(0,0,0,.06);
    margin-bottom: 8px;
}
.metric-value {
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1.1;
    color: #1E293B;
}
.metric-label {
    font-size: 0.82rem;
    font-weight: 500;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: .06em;
    margin-top: 4px;
}
.metric-sub {
    font-size: 0.78rem;
    color: #94A3B8;
    margin-top: 2px;
}
.section-header {
    font-size: 1.1rem;
    font-weight: 600;
    color: #1E293B;
    margin: 28px 0 12px;
    padding-bottom: 8px;
    border-bottom: 2px solid #E2E8F0;
}
.stPlotlyChart { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# DATA LADEN
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data
def laad_data(pad: str):
    with open(pad, encoding="utf-8") as f:
        raw = json.load(f)
    burgers = raw["burgers"]
    meta    = raw.get("meta", {})
    return burgers, meta

# ── Sidebar: bestandskeuze ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏙️ Metawereld")
    st.markdown("---")
    _default_json = str(Path(__file__).resolve().parent.parent / "metawereld_bevolking.json")
    json_pad = st.text_input("JSON-bestand", value=_default_json)
    if not Path(json_pad).exists():
        st.error(f"Bestand niet gevonden: `{json_pad}`")
        st.stop()

    burgers, meta = laad_data(json_pad)
    st.success(f"✓ {len(burgers):,} burgers geladen")
    st.markdown("---")
    st.markdown("### Filters")
    toon_overledenen = st.checkbox("Overledenen meenemen", value=True)
    geslacht_filter  = st.multiselect("Geslacht", ["M", "F"], default=["M", "F"])

# ── Gefilterde dataset ────────────────────────────────────────────────────────
gefilterd = [
    b for b in burgers
    if b["geslacht"] in geslacht_filter
    and (toon_overledenen or not b["overleden"])
]

# ── Basisberekeningen ─────────────────────────────────────────────────────────
levenden   = [b for b in gefilterd if not b["overleden"]]
overl      = [b for b in gefilterd if b["overleden"]]
mannen     = [b for b in gefilterd if b["geslacht"] == "M"]
vrouwen    = [b for b in gefilterd if b["geslacht"] == "F"]
ages_l     = [b["leeftijd"] for b in levenden if b["leeftijd"] is not None]
gem_leeftijd = round(sum(ages_l) / len(ages_l), 1) if ages_l else 0

bs_teller  = Counter(b["burgerlijkeStaat"] for b in gefilterd)
gem_teller = Counter(b["adres"]["gemeente"] for b in gefilterd
                     if b.get("adres") and b["adres"].get("gemeente"))
pos_teller = Counter(b["gezinsPositie"] for b in gefilterd if b["gezinsPositie"])
geb_teller = Counter(b["geboorteplaats"] for b in gefilterd)

n_gezinnen     = len({b["gezin_id"] for b in gefilterd if b["gezin_id"]})
n_koppels      = sum(1 for b in gefilterd if b["partner_rrn"]) // 2
n_eenouder     = sum(1 for b in gefilterd
                     if b["gezinsPositie"] == "referentiepersoon"
                     and not b["partner_rrn"] and b["kinderen_rrn"])
n_kinderen_rrn = sum(1 for b in gefilterd if b["kinderen_rrn"])
gem_kinderen   = round(sum(len(b["kinderen_rrn"]) for b in gefilterd
                           if b["kinderen_rrn"]) / max(n_kinderen_rrn, 1), 2)

# ══════════════════════════════════════════════════════════════════════════════
# PAGINATITEL
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"# 🏙️ Metawereld Bevolkingsdashboard")
st.markdown(
    f"**{len(gefilterd):,}** burgers weergegeven"
    + (f" (van {len(burgers):,} totaal)" if len(gefilterd) != len(burgers) else "")
    + f" · aangemaakt op {meta.get('aangemaakt', '?')}"
)

# ══════════════════════════════════════════════════════════════════════════════
# 1. KPI-KAARTEN
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📊 Kernstatistieken</div>', unsafe_allow_html=True)

def kaart(waarde, label, sub=""):
    return f"""<div class="metric-card">
        <div class="metric-value">{waarde}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-sub">{sub}</div>
    </div>"""

k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
with k1: st.markdown(kaart(f"{len(gefilterd):,}", "Totaal burgers"), unsafe_allow_html=True)
with k2: st.markdown(kaart(f"{len(levenden):,}", "Levenden", f"{len(overl):,} overledenen"), unsafe_allow_html=True)
with k3: st.markdown(kaart(f"{len(mannen):,}", "Mannen", f"{round(len(mannen)/max(len(gefilterd),1)*100,1)}%"), unsafe_allow_html=True)
with k4: st.markdown(kaart(f"{len(vrouwen):,}", "Vrouwen", f"{round(len(vrouwen)/max(len(gefilterd),1)*100,1)}%"), unsafe_allow_html=True)
with k5: st.markdown(kaart(f"{gem_leeftijd}", "Gem. leeftijd", f"mediaan {sorted(ages_l)[len(ages_l)//2] if ages_l else '?'} jr"), unsafe_allow_html=True)
with k6: st.markdown(kaart(f"{n_gezinnen:,}", "Gezinnen"), unsafe_allow_html=True)
with k7: st.markdown(kaart(f"{n_koppels:,}", "Koppels", f"{n_eenouder:,} eenouder"), unsafe_allow_html=True)
with k8: st.markdown(kaart(f"{gem_kinderen}", "Gem. kinderen", "per ouder met kinderen"), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# 2. LEEFTIJDSPYRAMIDE + LIJNGRAFIEK
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📈 Leeftijdsverdeling</div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["Lijngrafiek (per jaar)", "Piramide (5-jaargroepen)"])

# ── Lijngrafiek ───────────────────────────────────────────────────────────────
with tab1:
    cnt_M = defaultdict(int); cnt_F = defaultdict(int); cnt_T = defaultdict(int)
    for b in levenden:
        a = b["leeftijd"]
        if a is None: continue
        cnt_T[a] += 1
        if b["geslacht"] == "M": cnt_M[a] += 1
        else: cnt_F[a] += 1
    ages_x = sorted(cnt_T)
    fig_lijn = go.Figure()
    fig_lijn.add_trace(go.Scatter(x=ages_x, y=[cnt_T[a] for a in ages_x],
        name="Totaal", line=dict(color=DONKER, width=2.5),
        fill="tozeroy", fillcolor="rgba(30,41,59,0.06)"))
    fig_lijn.add_trace(go.Scatter(x=ages_x, y=[cnt_M[a] for a in ages_x],
        name="Mannen", line=dict(color=BLAUW, width=1.8),
        fill="tozeroy", fillcolor="rgba(59,130,246,0.08)"))
    fig_lijn.add_trace(go.Scatter(x=ages_x, y=[cnt_F[a] for a in ages_x],
        name="Vrouwen", line=dict(color=ROZE, width=1.8),
        fill="tozeroy", fillcolor="rgba(236,72,153,0.08)"))
    fig_lijn.update_layout(
        height=360, margin=dict(l=0,r=0,t=10,b=0),
        xaxis_title="Leeftijd", yaxis_title="Aantal",
        legend=dict(orientation="h", y=1.05),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_lijn, use_container_width=True)

# ── Piramide ──────────────────────────────────────────────────────────────────
with tab2:
    BANDEN = [(i, i+4) for i in range(0, 105, 5)]
    def groepeer(lst, banden):
        t = defaultdict(int)
        for b in lst:
            a = b["leeftijd"]
            if a is None: continue
            for lo, hi in banden:
                if lo <= a <= hi: t[lo] += 1; break
        return t
    gM = groepeer([b for b in levenden if b["geslacht"]=="M"], BANDEN)
    gF = groepeer([b for b in levenden if b["geslacht"]=="F"], BANDEN)
    labels_p = [f"{lo}–{hi}" for lo,hi in BANDEN]
    fig_pyr = go.Figure()
    fig_pyr.add_trace(go.Bar(
        y=labels_p, x=[-gM[lo] for lo,_ in BANDEN], name="Mannen",
        orientation="h", marker_color=BLAUW, opacity=0.85))
    fig_pyr.add_trace(go.Bar(
        y=labels_p, x=[gF[lo] for lo,_ in BANDEN], name="Vrouwen",
        orientation="h", marker_color=ROZE, opacity=0.85))
    fig_pyr.update_layout(
        barmode="relative", height=500, margin=dict(l=0,r=0,t=10,b=0),
        xaxis=dict(tickformat=",.0f", tickvals=[-500,-250,0,250,500],
                   ticktext=["500","250","0","250","500"]),
        legend=dict(orientation="h", y=1.02),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_pyr, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 3. BURGERLIJKE STAAT + GESLACHT
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">💍 Burgerlijke staat & Geslacht</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns([2, 2, 1])

with c1:
    bs_labels = list(bs_teller.keys())
    bs_vals   = list(bs_teller.values())
    kleuren_bs = [BLAUW, GROEN, ORANJE, ROZE, PAARS]
    fig_bs = go.Figure(go.Pie(
        labels=bs_labels, values=bs_vals,
        hole=0.52, marker_colors=kleuren_bs,
        textinfo="label+percent", textfont_size=11))
    fig_bs.update_layout(
        title="Burgerlijke staat", height=320,
        margin=dict(l=0,r=0,t=40,b=0), showlegend=False,
        paper_bgcolor="white")
    st.plotly_chart(fig_bs, use_container_width=True)

with c2:
    # Burgerlijke staat per geslacht (gestapelde balk)
    bs_per_g = defaultdict(lambda: defaultdict(int))
    for b in gefilterd:
        bs_per_g[b["geslacht"]][b["burgerlijkeStaat"]] += 1
    alle_bs = sorted(bs_teller)
    fig_bg = go.Figure()
    pal = [BLAUW, GROEN, ORANJE, ROZE, PAARS, GRIJS]
    for i, bs in enumerate(alle_bs):
        fig_bg.add_trace(go.Bar(
            name=bs,
            x=["Mannen","Vrouwen"],
            y=[bs_per_g["M"].get(bs,0), bs_per_g["F"].get(bs,0)],
            marker_color=pal[i % len(pal)]))
    fig_bg.update_layout(
        barmode="stack", title="Burgerlijke staat per geslacht",
        height=320, margin=dict(l=0,r=0,t=40,b=0),
        legend=dict(orientation="h", y=-0.15, font_size=10),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_bg, use_container_width=True)

with c3:
    # Geslachtsverhouding donut
    fig_g = go.Figure(go.Pie(
        labels=["Mannen","Vrouwen"],
        values=[len(mannen), len(vrouwen)],
        hole=0.6, marker_colors=[BLAUW, ROZE],
        textinfo="percent", textfont_size=12))
    fig_g.update_layout(
        title="Geslacht", height=320,
        margin=dict(l=0,r=0,t=40,b=0),
        paper_bgcolor="white", showlegend=True,
        legend=dict(orientation="h", y=-0.05))
    st.plotly_chart(fig_g, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 4. BURGERLIJKE STAAT PER LEEFTIJDSGROEP
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📊 Burgerlijke staat per leeftijdsgroep</div>', unsafe_allow_html=True)

BANDEN_BS = [(0,17),(18,24),(25,34),(35,49),(50,64),(65,79),(80,109)]
LABELS_BS  = ["0–17","18–24","25–34","35–49","50–64","65–79","80+"]
bs_age = defaultdict(lambda: defaultdict(int))
for b in gefilterd:
    a = b["leeftijd"]
    if a is None: continue
    for i,(lo,hi) in enumerate(BANDEN_BS):
        if lo <= a <= hi:
            bs_age[LABELS_BS[i]][b["burgerlijkeStaat"]] += 1; break

fig_bsa = go.Figure()
for i, bs in enumerate(sorted(bs_teller)):
    fig_bsa.add_trace(go.Bar(
        name=bs, x=LABELS_BS,
        y=[bs_age[lb].get(bs,0) for lb in LABELS_BS],
        marker_color=pal[i % len(pal)]))
fig_bsa.update_layout(
    barmode="stack", height=320, margin=dict(l=0,r=0,t=10,b=0),
    xaxis_title="Leeftijdsgroep", yaxis_title="Aantal",
    legend=dict(orientation="h", y=1.05, font_size=10),
    plot_bgcolor="white", paper_bgcolor="white",
    yaxis=dict(gridcolor="#F1F5F9"))
st.plotly_chart(fig_bsa, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 5. GEZINSSTRUCTUUR
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">👨‍👩‍👧‍👦 Gezinsstructuur</div>', unsafe_allow_html=True)
g1, g2, g3 = st.columns(3)

with g1:
    pos_labels = list(pos_teller.keys())
    pos_vals   = list(pos_teller.values())
    fig_pos = go.Figure(go.Pie(
        labels=pos_labels, values=pos_vals, hole=0.45,
        marker_colors=[BLAUW, ROZE, GROEN, ORANJE],
        textinfo="label+percent", textfont_size=11))
    fig_pos.update_layout(
        title="Gezinspositie", height=300,
        margin=dict(l=0,r=0,t=40,b=0), showlegend=False,
        paper_bgcolor="white")
    st.plotly_chart(fig_pos, use_container_width=True)

with g2:
    # Verdeling aantal kinderen
    kind_cnt = Counter(len(b["kinderen_rrn"]) for b in gefilterd)
    x_k = sorted(kind_cnt)[:8]
    fig_kid = go.Figure(go.Bar(
        x=[str(k) for k in x_k], y=[kind_cnt[k] for k in x_k],
        marker_color=GROEN, opacity=0.85))
    fig_kid.update_layout(
        title="Aantal kinderen per persoon", height=300,
        margin=dict(l=0,r=0,t=40,b=0),
        xaxis_title="Aantal kinderen", yaxis_title="Personen",
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_kid, use_container_width=True)

with g3:
    # Gezinstype
    n_twee_ouder  = sum(1 for b in gefilterd
                        if b["gezinsPositie"]=="referentiepersoon" and b["partner_rrn"] and b["kinderen_rrn"])
    n_koppel_zk   = sum(1 for b in gefilterd
                        if b["gezinsPositie"]=="referentiepersoon" and b["partner_rrn"] and not b["kinderen_rrn"])
    n_samengest   = sum(1 for b in gefilterd if b["gezinsPositie"]=="stiefkind")
    n_alleenst    = sum(1 for b in gefilterd
                        if b["gezinsPositie"]=="referentiepersoon" and not b["partner_rrn"] and not b["kinderen_rrn"])
    fig_gt = go.Figure(go.Bar(
        x=["2-oudergezin","Koppel z.k.","Eenouder","Stiefkind\n(pers.)","Alleenst."],
        y=[n_twee_ouder, n_koppel_zk, n_eenouder, n_samengest, n_alleenst],
        marker_color=[BLAUW, PAARS, ORANJE, ROZE, GRIJS], opacity=0.85))
    fig_gt.update_layout(
        title="Gezinstypes", height=300,
        margin=dict(l=0,r=0,t=40,b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_gt, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 6. GEOGRAFISCHE VERDELING
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">🗺️ Geografische verdeling</div>', unsafe_allow_html=True)
geo1, geo2 = st.columns(2)

with geo1:
    top_gem = gem_teller.most_common(15)
    fig_geo = go.Figure(go.Bar(
        x=[g[1] for g in top_gem],
        y=[g[0] for g in top_gem],
        orientation="h",
        marker_color=BLAUW, opacity=0.85))
    fig_geo.update_layout(
        title="Top 15 gemeenten (verblijf)", height=400,
        margin=dict(l=0,r=0,t=40,b=0),
        xaxis_title="Aantal inwoners",
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(autorange="reversed"),
        xaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_geo, use_container_width=True)

with geo2:
    top_geb = geb_teller.most_common(15)
    fig_geb = go.Figure(go.Bar(
        x=[g[1] for g in top_geb],
        y=[g[0] for g in top_geb],
        orientation="h",
        marker_color=GROEN, opacity=0.85))
    fig_geb.update_layout(
        title="Top 15 gemeenten (geboorteplaats)", height=400,
        margin=dict(l=0,r=0,t=40,b=0),
        xaxis_title="Aantal personen",
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(autorange="reversed"),
        xaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_geb, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 7. OVERLIJDENS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">💀 Overlijdens</div>', unsafe_allow_html=True)
ov1, ov2, ov3 = st.columns(3)

with ov1:
    # Sterftekans per leeftijdsgroep
    sterfband = defaultdict(lambda: {"totaal": 0, "overl": 0})
    for b in gefilterd:
        a = b.get("leeftijd")
        if a is None:
            dob = b.get("geboortedatum")
            if dob:
                try:
                    d = date.fromisoformat(dob)
                    a = (date.today() - d).days // 365
                except (ValueError, TypeError):
                    a = None
        if a is None:
            continue
        for i, (lo, hi) in enumerate(BANDEN_BS):
            if lo <= a <= hi:
                sterfband[LABELS_BS[i]]["totaal"] += 1
                if b["overleden"]:
                    sterfband[LABELS_BS[i]]["overl"] += 1
                break
    kans = [round(sterfband[lb]["overl"]/max(sterfband[lb]["totaal"],1)*100,1) for lb in LABELS_BS]
    fig_ov = go.Figure(go.Bar(x=LABELS_BS, y=kans, marker_color=ROZE, opacity=0.85))
    fig_ov.update_layout(
        title="Sterftekans per leeftijdsgroep (%)", height=300,
        margin=dict(l=0,r=0,t=40,b=0),
        yaxis_title="%", plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_ov, use_container_width=True)

with ov2:
    # Overlijdensplaats top 10
    ovpl = Counter(b["overlijdensplaats"] for b in overl if b["overlijdensplaats"])
    top_ovpl = ovpl.most_common(10)
    fig_ovpl = go.Figure(go.Bar(
        x=[g[1] for g in top_ovpl], y=[g[0] for g in top_ovpl],
        orientation="h", marker_color=ORANJE, opacity=0.85))
    fig_ovpl.update_layout(
        title="Top 10 overlijdensplaatsen", height=300,
        margin=dict(l=0,r=0,t=40,b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(autorange="reversed"),
        xaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_ovpl, use_container_width=True)

with ov3:
    # Overledenen per geslacht donut
    ov_m = sum(1 for b in overl if b["geslacht"]=="M")
    ov_f = sum(1 for b in overl if b["geslacht"]=="F")
    fig_ovg = go.Figure(go.Pie(
        labels=["Mannen","Vrouwen"], values=[ov_m, ov_f],
        hole=0.55, marker_colors=[BLAUW, ROZE],
        textinfo="label+percent", textfont_size=12))
    fig_ovg.update_layout(
        title=f"Overledenen per geslacht (n={len(overl):,})",
        height=300, margin=dict(l=0,r=0,t=40,b=0),
        paper_bgcolor="white", showlegend=False)
    st.plotly_chart(fig_ovg, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 8. NAMEN – TOP VOOR- EN FAMILIENAMEN
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📝 Meest voorkomende namen</div>', unsafe_allow_html=True)
n1, n2, n3, n4 = st.columns(4)

def naam_bar(teller, kleur, titel):
    top = teller.most_common(10)
    fig = go.Figure(go.Bar(
        x=[t[1] for t in top], y=[t[0] for t in top],
        orientation="h", marker_color=kleur, opacity=0.85))
    fig.update_layout(
        title=titel, height=320, margin=dict(l=0,r=0,t=40,b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(autorange="reversed"),
        xaxis=dict(gridcolor="#F1F5F9"))
    return fig

with n1:
    vn_m = Counter(b["voornaam"] for b in gefilterd if b["geslacht"]=="M")
    st.plotly_chart(naam_bar(vn_m, BLAUW, "Top voornamen – mannen"), use_container_width=True)
with n2:
    vn_f = Counter(b["voornaam"] for b in gefilterd if b["geslacht"]=="F")
    st.plotly_chart(naam_bar(vn_f, ROZE, "Top voornamen – vrouwen"), use_container_width=True)
with n3:
    fn_m = Counter(b["familienaam"] for b in gefilterd if b["geslacht"]=="M")
    st.plotly_chart(naam_bar(fn_m, PAARS, "Top familienamen – mannen"), use_container_width=True)
with n4:
    fn_f = Counter(b["familienaam"] for b in gefilterd if b["geslacht"]=="F")
    st.plotly_chart(naam_bar(fn_f, ORANJE, "Top familienamen – vrouwen"), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 9. RELATIENETWERK – LEEFTIJDSVERSCHIL PARTNERS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">❤️ Partners & leeftijdsverschil</div>', unsafe_allow_html=True)

rrn_map = {b["rijksregisternummer"]: b for b in gefilterd}
diffs, ages_p1, ages_p2 = [], [], []
seen = set()
for b in gefilterd:
    r1, r2 = b["rijksregisternummer"], b["partner_rrn"]
    if not r2: continue
    paar = tuple(sorted([r1, r2]))
    if paar in seen: continue
    seen.add(paar)
    partner = rrn_map.get(r2)
    if not partner: continue
    a1, a2 = b["leeftijd"], partner["leeftijd"]
    if a1 is None or a2 is None: continue
    diffs.append(abs(a1 - a2))
    ages_p1.append(a1); ages_p2.append(a2)

p1, p2 = st.columns(2)
with p1:
    fig_diff = go.Figure(go.Histogram(
        x=diffs, nbinsx=25,
        marker_color=PAARS, opacity=0.82,
        xbins=dict(start=0, end=max(diffs or [0])+1, size=1)))
    gem_diff = round(sum(diffs)/len(diffs),1) if diffs else 0
    fig_diff.add_vline(x=gem_diff, line_dash="dash", line_color=ROZE,
                       annotation_text=f"  gem. {gem_diff} jr")
    fig_diff.update_layout(
        title=f"Leeftijdsverschil partners (n={len(diffs):,} koppels)",
        height=320, margin=dict(l=0,r=0,t=40,b=0),
        xaxis_title="Verschil (jaar)", yaxis_title="Aantal koppels",
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_diff, use_container_width=True)

with p2:
    fig_scat = go.Figure(go.Scatter(
        x=ages_p1, y=ages_p2, mode="markers",
        marker=dict(color=PAARS, size=4, opacity=0.35),
        hovertemplate="P1: %{x} jr<br>P2: %{y} jr<extra></extra>"))
    mx = max(max(ages_p1 or [0]), max(ages_p2 or [0])) + 5
    fig_scat.add_trace(go.Scatter(x=[0,mx], y=[0,mx], mode="lines",
        line=dict(color=GRIJS, dash="dot", width=1), showlegend=False))
    fig_scat.update_layout(
        title="Leeftijd partner 1 vs. partner 2",
        height=320, margin=dict(l=0,r=0,t=40,b=0),
        xaxis_title="Leeftijd partner 1", yaxis_title="Leeftijd partner 2",
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(gridcolor="#F1F5F9"), yaxis=dict(gridcolor="#F1F5F9"))
    st.plotly_chart(fig_scat, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 10. RUWE DATA PREVIEW
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">🔍 Gegevens preview</div>', unsafe_allow_html=True)
n_preview = st.slider("Aantal rijen", 5, 100, 20)
df = pd.DataFrame([{
    "RRN"           : b["rijksregisternummer"],
    "Naam"          : f"{b['voornaam']} {b['familienaam']}",
    "Geslacht"      : b["geslacht"],
    "Geboortedatum" : b["geboortedatum"],
    "Leeftijd"      : b["leeftijd"],
    "Gemeente"      : b["adres"]["gemeente"] if b.get("adres") else "",
    "Burgerlijke staat": b["burgerlijkeStaat"],
    "Gezinspositie" : b["gezinsPositie"],
    "Kinderen"      : len(b["kinderen_rrn"]),
    "Overleden"     : "✓" if b["overleden"] else "",
} for b in gefilterd[:n_preview]])
st.dataframe(df, use_container_width=True, hide_index=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"<small>Metawereld · {len(burgers):,} fictieve burgers · "
    "Leeftijdsverdeling: Statbel 2025 · RRN: wet 8 aug 1983</small>",
    unsafe_allow_html=True)