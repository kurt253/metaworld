"""
streamlit/overzicht_nummers.py  -  Overzicht RRN- en BIS-nummers
Gebruik: streamlit run streamlit/overzicht_nummers.py
"""

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ── Paden ─────────────────────────────────────────────────────────────────────
_ROOT    = Path(__file__).resolve().parent.parent
_BEV_DIR = _ROOT / "Bevolking"
_RRN_PAD = _BEV_DIR / "rrn_lijst.json"
_BIS_PAD = _BEV_DIR / "bis_lijst.json"
_REL_PAD = _BEV_DIR / "relaties.json"
_CFG_PAD = _ROOT / "config.json"


# ── Data laden ────────────────────────────────────────────────────────────────
@st.cache_data
def laad_data():
    with open(_RRN_PAD, encoding="utf-8") as f:
        rrn_data = json.load(f)
    with open(_BIS_PAD, encoding="utf-8") as f:
        bis_data = json.load(f)
    with open(_CFG_PAD, encoding="utf-8") as f:
        cfg = json.load(f)

    df_rrn = pd.DataFrame(rrn_data["rrn_lijst"])
    df_bis = pd.DataFrame(bis_data["bis_lijst"])

    df_rrn["geboortedatum"] = pd.to_datetime(df_rrn["geboortedatum"])
    df_bis["geboortedatum"] = pd.to_datetime(df_bis["geboortedatum"], errors="coerce")

    rel_data = {}
    if _REL_PAD.exists():
        with open(_REL_PAD, encoding="utf-8") as f:
            rel_data = json.load(f)

    return rrn_data["meta"], bis_data["meta"], df_rrn, df_bis, cfg, rel_data


# ── Leeftijdsbanden ───────────────────────────────────────────────────────────
BANDEN = [
    (0, 4), (5, 9), (10, 14), (15, 19), (20, 24),
    (25, 29), (30, 34), (35, 39), (40, 44), (45, 49),
    (50, 54), (55, 59), (60, 64), (65, 69), (70, 74),
    (75, 79), (80, 84), (85, 89), (90, 94), (95, 99), (100, 109),
]

def label(lo, hi):
    return f"{lo}-{hi}"

def leeftijdsband(df):
    """Tel mannen en vrouwen per leeftijdsband."""
    rijen = []
    for lo, hi in BANDEN:
        groep = df[(df["leeftijd"] >= lo) & (df["leeftijd"] <= hi)]
        rijen.append({
            "band"   : label(lo, hi),
            "mannen" : (groep["geslacht"] == "M").sum(),
            "vrouwen": (groep["geslacht"] == "F").sum(),
        })
    return pd.DataFrame(rijen)


# ── Grafieken ─────────────────────────────────────────────────────────────────
BLAUW  = "#3B82F6"
ROZE   = "#EC4899"
GRIJS  = "#6B7280"


def fig_piramide(df, titel):
    band_df = leeftijdsband(df)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Mannen",
        x=-band_df["mannen"],
        y=band_df["band"],
        orientation="h",
        marker_color=BLAUW,
        hovertemplate="%{customdata}<br>Mannen<extra></extra>",
        customdata=band_df["mannen"],
    ))
    fig.add_trace(go.Bar(
        name="Vrouwen",
        x=band_df["vrouwen"],
        y=band_df["band"],
        orientation="h",
        marker_color=ROZE,
        hovertemplate="%{x}<br>Vrouwen<extra></extra>",
    ))
    max_val = max(band_df[["mannen", "vrouwen"]].max())
    tick_step = max(1, max_val // 5)
    ticks = list(range(0, max_val + tick_step, tick_step))
    fig.update_layout(
        title=titel,
        barmode="overlay",
        height=520,
        xaxis=dict(
            tickvals=[-t for t in ticks] + ticks,
            ticktext=[str(t) for t in ticks] + [str(t) for t in ticks],
            title="Aantal",
        ),
        yaxis=dict(title="Leeftijdsband"),
        legend=dict(orientation="h", y=1.05),
        margin=dict(l=10, r=10, t=60, b=40),
    )
    return fig


def fig_geslacht_pie(df, titel):
    m = (df["geslacht"] == "M").sum()
    v = (df["geslacht"] == "F").sum()
    fig = go.Figure(go.Pie(
        labels=["Mannen", "Vrouwen"],
        values=[m, v],
        marker_colors=[BLAUW, ROZE],
        hole=0.4,
        textinfo="label+percent",
    ))
    fig.update_layout(title=titel, height=300, margin=dict(l=10, r=10, t=50, b=10),
                      showlegend=False)
    return fig


def fig_leeftijd_histogram(df, titel, kleur):
    fig = go.Figure(go.Histogram(
        x=df["leeftijd"],
        nbinsx=22,
        marker_color=kleur,
        opacity=0.85,
    ))
    fig.update_layout(
        title=titel,
        xaxis_title="Leeftijd",
        yaxis_title="Aantal",
        height=300,
        margin=dict(l=10, r=10, t=50, b=40),
        bargap=0.05,
    )
    return fig


def fig_bis_types(df_bis, meta_bis):
    type_a = meta_bis["type_A_geboortedatum_gekend"]
    type_b = meta_bis["type_B_geboortedatum_ongekend"]
    fig = go.Figure(go.Bar(
        x=["Type A<br>(DOB gekend)", "Type B<br>(DOB ongekend)"],
        y=[type_a, type_b],
        marker_color=[BLAUW, GRIJS],
        text=[f"{type_a:,}", f"{type_b:,}"],
        textposition="outside",
    ))
    fig.update_layout(
        title="BIS-nummers: verdeling per type",
        yaxis_title="Aantal",
        height=300,
        margin=dict(l=10, r=10, t=50, b=40),
    )
    return fig


# ── Paginaopbouw ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Overzicht nummers", layout="wide")
st.title("Overzicht RRN- en BIS-nummers")

if not _RRN_PAD.exists() or not _BIS_PAD.exists():
    st.error(
        "Bestanden niet gevonden. "
        "Voer eerst `python scripts/genereer_nummers.py` uit."
    )
    st.stop()

meta_rrn, meta_bis, df_rrn, df_bis, cfg, rel_data = laad_data()

# ── Metainfo ──────────────────────────────────────────────────────────────────
with st.expander("Generatie-instellingen", expanded=False):
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Aanmaakdatum", meta_rrn["aanmaakdatum"])
    col2.metric("Seed", meta_rrn["seed"])
    col3.metric("Totaal RRN", f"{meta_rrn['totaal']:,}")
    col4.metric("Totaal BIS", f"{meta_bis['totaal']:,}")

st.divider()

# ── Twee tabs ─────────────────────────────────────────────────────────────────
tab_rrn, tab_bis, tab_vergelijk, tab_persoon = st.tabs(
    ["Rijksregisternummers (RRN)", "BIS-nummers", "Vergelijking", "Persoon"]
)

# ═══ TAB RRN ══════════════════════════════════════════════════════════════════
with tab_rrn:
    st.subheader("Rijksregisternummers")

    s = meta_rrn["statistieken"]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Totaal", f"{s['totaal']:,}")
    c2.metric("Mannen", f"{s['mannen']:,}")
    c3.metric("Vrouwen", f"{s['vrouwen']:,}")
    c4.metric("Gem. leeftijd", s["gemiddelde_leeftijd"])
    c5.metric("Leeftijdsbereik", f"{s['min_leeftijd']} - {s['max_leeftijd']}")

    col_l, col_r = st.columns([2, 1])
    with col_l:
        st.plotly_chart(fig_piramide(df_rrn, "Leeftijdspiramide RRN"), use_container_width=True)
    with col_r:
        st.plotly_chart(fig_geslacht_pie(df_rrn, "Geslacht RRN"), use_container_width=True)
        st.plotly_chart(fig_leeftijd_histogram(df_rrn, "Leeftijdsverdeling RRN", BLAUW),
                        use_container_width=True)

    with st.expander("Voorbeeldrecords (eerste 20)", expanded=False):
        st.dataframe(
            df_rrn.head(20)[["rrn", "geboortedatum", "geslacht", "leeftijd"]],
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Volledige tabel downloaden", expanded=False):
        csv = df_rrn.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download RRN als CSV",
            data=csv,
            file_name="rrn_lijst.csv",
            mime="text/csv",
        )

# ═══ TAB BIS ══════════════════════════════════════════════════════════════════
with tab_bis:
    st.subheader("BIS-nummers")

    sb = meta_bis["statistieken"]
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Totaal", f"{sb['totaal']:,}")
    c2.metric("Mannen", f"{sb['mannen']:,}")
    c3.metric("Vrouwen", f"{sb['vrouwen']:,}")
    c4.metric("Gem. leeftijd", sb["gemiddelde_leeftijd"])
    c5.metric("Type A (DOB gekend)", f"{meta_bis['type_A_geboortedatum_gekend']:,}")
    c6.metric("Type B (DOB ongekend)", f"{meta_bis['type_B_geboortedatum_ongekend']:,}")

    col_l, col_r = st.columns([2, 1])
    with col_l:
        st.plotly_chart(fig_piramide(df_bis, "Leeftijdspiramide BIS"), use_container_width=True)
    with col_r:
        st.plotly_chart(fig_geslacht_pie(df_bis, "Geslacht BIS"), use_container_width=True)
        st.plotly_chart(fig_bis_types(df_bis, meta_bis), use_container_width=True)

    with st.expander("Voorbeeldrecords (eerste 20)", expanded=False):
        toon_cols = ["bis", "geboortedatum", "geslacht", "leeftijd", "type_omschrijving"]
        st.dataframe(
            df_bis.head(20)[toon_cols],
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Volledige tabel downloaden", expanded=False):
        csv_bis = df_bis.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download BIS als CSV",
            data=csv_bis,
            file_name="bis_lijst.csv",
            mime="text/csv",
        )

# ═══ TAB VERGELIJKING ═════════════════════════════════════════════════════════
with tab_vergelijk:
    st.subheader("RRN vs BIS - vergelijking")

    # Gecombineerde leeftijdspiramide naast elkaar
    band_rrn = leeftijdsband(df_rrn)
    band_bis = leeftijdsband(df_bis)

    fig_vgl = make_subplots(
        rows=1, cols=2,
        subplot_titles=["RRN - leeftijdspiramide", "BIS - leeftijdspiramide"],
        shared_yaxes=True,
    )
    for trace in fig_piramide(df_rrn, "").data:
        fig_vgl.add_trace(trace, row=1, col=1)
    for trace in fig_piramide(df_bis, "").data:
        t = go.Bar(
            name=trace.name,
            x=trace.x,
            y=trace.y,
            orientation="h",
            marker_color=trace.marker.color,
            showlegend=False,
        )
        fig_vgl.add_trace(t, row=1, col=2)
    fig_vgl.update_layout(
        height=520,
        barmode="overlay",
        margin=dict(l=10, r=10, t=60, b=40),
    )
    st.plotly_chart(fig_vgl, use_container_width=True)

    # Statistieken naast elkaar
    st.markdown("#### Statistieken")
    tabel = pd.DataFrame({
        "Statistiek"    : ["Totaal", "Mannen", "Vrouwen", "% Mannen",
                           "Gem. leeftijd", "Min leeftijd", "Max leeftijd"],
        "RRN"           : [
            f"{s['totaal']:,}",
            f"{s['mannen']:,}",
            f"{s['vrouwen']:,}",
            f"{s['mannen'] / s['totaal'] * 100:.1f} %",
            s["gemiddelde_leeftijd"],
            s["min_leeftijd"],
            s["max_leeftijd"],
        ],
        "BIS"           : [
            f"{sb['totaal']:,}",
            f"{sb['mannen']:,}",
            f"{sb['vrouwen']:,}",
            f"{sb['mannen'] / sb['totaal'] * 100:.1f} %",
            sb["gemiddelde_leeftijd"],
            sb["min_leeftijd"],
            sb["max_leeftijd"],
        ],
    })
    st.dataframe(tabel, use_container_width=True, hide_index=True)

# ═══ TAB PERSOON ══════════════════════════════════════════════════════════════
with tab_persoon:

    # Opzoekindex en hulpfunctie — eenmalig gebouwd voor de hele tab
    persoon_idx = df_rrn.set_index("rrn")

    def persoon_rij(r):
        if r not in persoon_idx.index:
            return None
        pr = persoon_idx.loc[r]
        return {
            "RRN"          : r,
            "Geslacht"     : "Man" if pr["geslacht"] == "M" else "Vrouw",
            "Geboortedatum": str(pr["geboortedatum"].date()),
            "Leeftijd"     : int(pr["leeftijd"]),
        }

    # ── Zoek individuele persoon ───────────────────────────────────────────────
    st.subheader("Persoon opzoeken")
    zoek = st.text_input(
        "RRN (11 cijfers)",
        placeholder="bv. 45110499801",
        max_chars=11,
    ).strip()

    if not zoek:
        st.info("Geef een RRN in om de details te zien.")
    else:
        rij = df_rrn[df_rrn["rrn"] == zoek]
        if rij.empty:
            st.error(f"RRN **{zoek}** niet gevonden in de lijst.")
        else:
            p = rij.iloc[0]

            # Basisgegevens
            st.markdown("### Basisgegevens")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("RRN", p["rrn"])
            c2.metric("Geslacht", "Man" if p["geslacht"] == "M" else "Vrouw")
            c3.metric("Geboortedatum", str(p["geboortedatum"].date()))
            c4.metric("Leeftijd", f"{int(p['leeftijd'])} jaar")

            if not rel_data:
                st.warning("Geen relaties.json gevonden. Voer eerst `create_society()` uit.")
            else:
                rrn = p["rrn"]
                st.divider()

                # Partner
                st.markdown("### Partner")
                partner_rec = next(
                    (r for r in rel_data.get("partnerschappen", [])
                     if r["persoon1_rrn"] == rrn or r["persoon2_rrn"] == rrn),
                    None,
                )
                if partner_rec:
                    partner_rrn = (partner_rec["persoon2_rrn"]
                                   if partner_rec["persoon1_rrn"] == rrn
                                   else partner_rec["persoon1_rrn"])
                    pr = persoon_rij(partner_rrn)
                    if pr:
                        st.markdown(f"**Relatietype:** {partner_rec['type'].capitalize()}")
                        st.dataframe(pd.DataFrame([pr]), use_container_width=True,
                                     hide_index=True)
                    else:
                        st.write(f"Partner RRN: {partner_rrn} (niet in RRN-lijst)")
                else:
                    st.write("Geen partner geregistreerd.")

                st.divider()

                # Ouders
                st.markdown("### Ouders")
                ouder_recs = [r for r in rel_data.get("ouder_kind_banden", [])
                              if r["kind_rrn"] == rrn]
                if ouder_recs:
                    ouders = [pr for r in ouder_recs
                              if (pr := persoon_rij(r["ouder_rrn"])) is not None]
                    for rec, pr in zip(ouder_recs, ouders):
                        pr["Rol"] = rec["ouder_rol"].capitalize()
                    if ouders:
                        st.dataframe(pd.DataFrame(ouders)[["Rol","RRN","Geslacht",
                                                            "Geboortedatum","Leeftijd"]],
                                     use_container_width=True, hide_index=True)
                else:
                    st.write("Geen ouders geregistreerd.")

                st.divider()

                # Kinderen
                st.markdown("### Kinderen")
                kind_recs = [r for r in rel_data.get("ouder_kind_banden", [])
                             if r["ouder_rrn"] == rrn]
                if kind_recs:
                    kinderen = [pr for r in kind_recs
                                if (pr := persoon_rij(r["kind_rrn"])) is not None]
                    if kinderen:
                        st.dataframe(
                            pd.DataFrame(kinderen)[["RRN","Geslacht",
                                                    "Geboortedatum","Leeftijd"]],
                            use_container_width=True, hide_index=True,
                        )
                        st.caption(f"{len(kinderen)} kind(eren) gevonden.")
                else:
                    st.write("Geen kinderen geregistreerd.")

    # ── Overzichtslijsten ──────────────────────────────────────────────────────
    if rel_data:
        st.divider()

        ouder_rrns   = {r["ouder_rrn"] for r in rel_data.get("ouder_kind_banden", [])}
        kind_rrns    = {r["kind_rrn"]  for r in rel_data.get("ouder_kind_banden", [])}

        def _df_voor_lijst(mask_rrns):
            df = df_rrn[~df_rrn["rrn"].isin(mask_rrns)][
                ["rrn", "geslacht", "geboortedatum", "leeftijd"]
            ].copy()
            df["geboortedatum"] = df["geboortedatum"].dt.date.astype(str)
            df["geslacht"] = df["geslacht"].map({"M": "Man", "F": "Vrouw"})
            df = df.sort_values("leeftijd").reset_index(drop=True)
            df.columns = ["RRN", "Geslacht", "Geboortedatum", "Leeftijd"]
            return df

        df_zk = _df_voor_lijst(ouder_rrns)   # zonder kinderen
        df_zo = _df_voor_lijst(kind_rrns)    # zonder ouders

        col_l, col_r = st.columns(2)

        with col_l:
            st.markdown(f"#### Zonder kinderen &nbsp; `{len(df_zk):,}`")
            st.dataframe(df_zk, use_container_width=True, hide_index=True, height=350)
            csv_zk = df_zk.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", csv_zk,
                               "zonder_kinderen.csv", "text/csv",
                               key="dl_zk")

        with col_r:
            st.markdown(f"#### Zonder ouders &nbsp; `{len(df_zo):,}`")
            st.dataframe(df_zo, use_container_width=True, hide_index=True, height=350)
            csv_zo = df_zo.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", csv_zo,
                               "zonder_ouders.csv", "text/csv",
                               key="dl_zo")
