import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import glob
import os

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Food Nutrition Dashboard",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  –  Sales-Dashboard-style theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

/* ── Global ── */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif;
    background-color: #f0f4f8;
    color: #1a2d42;
}
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Header Bar ── */
.dash-header {
    background: #ffffff;
    border-bottom: 3px solid #0a5fa3;
    padding: 14px 32px;
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 0;
}
.dash-header-icon {
    font-size: 30px;
}
.dash-header-title {
    font-size: 24px;
    font-weight: 800;
    color: #0a3d6b;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

/* ── KPI Banner ── */
.kpi-banner {
    background: linear-gradient(135deg, #0a5fa3 0%, #0e7ec9 100%);
    padding: 18px 32px;
    display: flex;
    gap: 0;
    margin-bottom: 0;
}
.kpi-item {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 14px;
    border-right: 1px solid rgba(255,255,255,0.2);
    padding: 0 28px;
}
.kpi-item:first-child { padding-left: 0; }
.kpi-item:last-child  { border-right: none; }
.kpi-icon { font-size: 28px; }
.kpi-label {
    font-size: 13px;
    font-weight: 600;
    color: rgba(255,255,255,0.8);
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 2px;
}
.kpi-value {
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
}

/* ── Main layout wrapper ── */
.main-wrapper {
    display: flex;
    gap: 0;
    height: calc(100vh - 130px);
    overflow: hidden;
}

/* ── Left Control Panel ── */
.left-panel {
    width: 220px;
    min-width: 220px;
    background: #ffffff;
    border-right: 2px solid #d0dce8;
    display: flex;
    flex-direction: column;
    padding: 0;
    overflow: hidden;
}

/* Filter buttons */
.filter-btn {
    display: block;
    width: 100%;
    text-align: left;
    padding: 10px 18px;
    background: #0a5fa3;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: none;
    border-bottom: 1px solid rgba(255,255,255,0.15);
    cursor: pointer;
    transition: background 0.2s;
}
.filter-btn:hover        { background: #0e7ec9; }
.filter-btn.inactive     { background: #dde6f0; color: #0a3d6b; }
.filter-btn.inactive:hover { background: #c5d5e8; }

/* Scrollable list containers */
.list-container {
    flex: 1;
    overflow-y: auto;
    border-top: 2px solid #d0dce8;
}
.list-header {
    background: #0a3d6b;
    color: #ffffff;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    padding: 7px 14px;
    position: sticky;
    top: 0;
    z-index: 1;
}
.list-item {
    display: flex;
    justify-content: space-between;
    padding: 7px 14px;
    font-size: 12px;
    border-bottom: 1px solid #eaf0f6;
    transition: background 0.15s;
}
.list-item:hover { background: #eaf4ff; }
.list-item-name  { color: #1a2d42; font-weight: 500; max-width: 130px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.list-item-val   { color: #0a5fa3; font-weight: 700; white-space: nowrap; }

/* ── Chart Grid ── */
.chart-grid {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: 1fr 1fr;
    gap: 12px;
    padding: 14px;
    background: #f0f4f8;
    overflow: hidden;
}
.chart-cell {
    background: #ffffff;
    border-radius: 6px;
    border: 1px solid #d0dce8;
    box-shadow: 0 2px 8px rgba(10,63,107,0.07);
    overflow: hidden;
}
.chart-title {
    font-size: 14px;
    font-weight: 700;
    color: #0a3d6b;
    padding: 10px 16px 4px 16px;
    border-bottom: 2px solid #eaf0f6;
}

/* hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton          { display: none; }

/* Streamlit plotly container fixes */
.stPlotlyChart { padding: 0 !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    csv_files = sorted(glob.glob(
        os.path.join(os.path.dirname(__file__), "FOOD-DATA-GROUP*.csv")
    ))
    if not csv_files:
        csv_files = sorted(glob.glob("FOOD-DATA-GROUP*.csv"))
    dfs = []
    for fp in csv_files:
        group = os.path.basename(fp).replace("FOOD-DATA-", "").replace(".csv", "")
        try:
            df = pd.read_csv(fp)
            df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
            if "food" in df.columns:
                df["food"] = df["food"].str.strip().str.title()
            df["Group"] = group
            dfs.append(df)
        except Exception:
            pass
    if not dfs:
        return pd.DataFrame()
    combined = pd.concat(dfs, ignore_index=True)
    combined["_fl"] = combined["food"].str.lower()
    combined = combined.drop_duplicates(subset=["_fl"]).drop(columns=["_fl"])
    return combined.fillna(0)


df_raw = load_data()
if df_raw.empty:
    st.error("No FOOD-DATA-GROUP*.csv files found. Please check your workspace.")
    st.stop()

ALL_GROUPS = sorted(df_raw["Group"].unique())

# ─────────────────────────────────────────────
# SESSION STATE – active group filter
# ─────────────────────────────────────────────
if "active_groups" not in st.session_state:
    st.session_state.active_groups = list(ALL_GROUPS)


# ─────────────────────────────────────────────
# FILTERED DATAFRAME
# ─────────────────────────────────────────────
df = df_raw[df_raw["Group"].isin(st.session_state.active_groups)].copy()

# ─────────────────────────────────────────────
# COLOUR PALETTE  (steel-blue shades)
# ─────────────────────────────────────────────
BLUES = ["#0a5fa3", "#1278c8", "#2196e0", "#4db3f5", "#85cef7", "#b8e3fc"]
CHART_TEMPLATE = "plotly_white"
AXIS_COLOR     = "#d0dce8"
TEXT_COLOR     = "#0a3d6b"


# ─────────────────────────────────────────────
# KPI VALUES
# ─────────────────────────────────────────────
total_foods   = len(df)
avg_calories  = df["Caloric Value"].mean()
avg_nd        = df["Nutrition Density"].mean()


# ══════════════════════════════════════════════
# RENDER HEADER
# ══════════════════════════════════════════════
st.markdown(f"""
<div class="dash-header">
  <span class="dash-header-icon">🥗</span>
  <span class="dash-header-title">Food Nutrition Dashboard</span>
</div>
""", unsafe_allow_html=True)

# ── KPI Banner ──
st.markdown(f"""
<div class="kpi-banner">
  <div class="kpi-item">
    <span class="kpi-icon">🍽️</span>
    <div>
      <div class="kpi-label">Total Foods Cataloged</div>
      <div class="kpi-value">{total_foods:,}</div>
    </div>
  </div>
  <div class="kpi-item">
    <span class="kpi-icon">🔥</span>
    <div>
      <div class="kpi-label">Avg Caloric Density</div>
      <div class="kpi-value">{avg_calories:.2f} kcal</div>
    </div>
  </div>
  <div class="kpi-item">
    <span class="kpi-icon">⭐</span>
    <div>
      <div class="kpi-label">Avg Nutrition Quality</div>
      <div class="kpi-value">{avg_nd:.3f}</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# MAIN CONTENT  –  left panel + 2×2 chart grid
# ══════════════════════════════════════════════
left_col, chart_col = st.columns([1, 5])

# ─────────────────────────────────────────────
# LEFT PANEL
# ─────────────────────────────────────────────
with left_col:

    st.markdown("**📂 Food Groups**")
    # One toggle button per group
    for grp in ALL_GROUPS:
        is_active = grp in st.session_state.active_groups
        label = f"{'✔ ' if is_active else ''}{grp}"
        btn_type = "primary" if is_active else "secondary"
        if st.button(label, key=f"btn_{grp}", use_container_width=True, type=btn_type):
            if is_active and len(st.session_state.active_groups) > 1:
                st.session_state.active_groups.remove(grp)
            elif not is_active:
                st.session_state.active_groups.append(grp)
            st.rerun()

    st.markdown("---")

    # ── Scrollable list 1 : Top Caloric Foods ──
    st.markdown("**🔥 Top Caloric Foods**")
    top_cal = df.nlargest(20, "Caloric Value")[["food", "Caloric Value"]]
    cal_html = "<div style='max-height:200px;overflow-y:auto;border:1px solid #d0dce8;border-radius:4px;'>"
    cal_html += "<div class='list-header'>Food &nbsp;|&nbsp; kcal</div>"
    for _, row in top_cal.iterrows():
        cal_html += (
            f"<div class='list-item'>"
            f"<span class='list-item-name' title='{row['food']}'>{row['food']}</span>"
            f"<span class='list-item-val'>{row['Caloric Value']:.0f}</span>"
            f"</div>"
        )
    cal_html += "</div>"
    st.markdown(cal_html, unsafe_allow_html=True)

    st.markdown(" ")

    # ── Scrollable list 2 : Top Protein Foods ──
    st.markdown("**💪 Top Protein Foods**")
    top_prot = df.nlargest(20, "Protein")[["food", "Protein"]]
    prot_html = "<div style='max-height:200px;overflow-y:auto;border:1px solid #d0dce8;border-radius:4px;'>"
    prot_html += "<div class='list-header'>Food &nbsp;|&nbsp; Protein (g)</div>"
    for _, row in top_prot.iterrows():
        prot_html += (
            f"<div class='list-item'>"
            f"<span class='list-item-name' title='{row['food']}'>{row['food']}</span>"
            f"<span class='list-item-val'>{row['Protein']:.1f}g</span>"
            f"</div>"
        )
    prot_html += "</div>"
    st.markdown(prot_html, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 2 × 2 CHART GRID
# ─────────────────────────────────────────────
with chart_col:

    r1c1, r1c2 = st.columns(2)
    r2c1, r2c2 = st.columns(2)

    # ── Chart layout helper ──
    CHART_H = 310
    MARGIN   = dict(t=40, b=40, l=50, r=20)

    def chart_layout(fig, title):
        fig.update_layout(
            title=dict(text=title, font=dict(size=14, color=TEXT_COLOR, family="Inter"), x=0),
            template=CHART_TEMPLATE,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            margin=MARGIN,
            height=CHART_H,
            font=dict(family="Inter", color=TEXT_COLOR),
            xaxis=dict(gridcolor=AXIS_COLOR, linecolor=AXIS_COLOR, tickfont=dict(size=11)),
            yaxis=dict(gridcolor=AXIS_COLOR, linecolor=AXIS_COLOR, tickfont=dict(size=11)),
        )
        return fig

    # ──────────────────────────────────────────
    # TOP LEFT:  Bar chart – Avg Calories by Group
    # ──────────────────────────────────────────
    with r1c1:
        st.markdown("<div class='chart-title'>🍽️ Average Calories by Food Group</div>", unsafe_allow_html=True)
        grp_cal = (
            df.groupby("Group")["Caloric Value"]
            .mean()
            .reset_index()
            .rename(columns={"Caloric Value": "Avg Calories"})
            .sort_values("Avg Calories")
        )
        fig1 = px.bar(
            grp_cal, x="Group", y="Avg Calories",
            color="Group",
            color_discrete_sequence=BLUES,
            text="Avg Calories",
        )
        fig1.update_traces(texttemplate="%{text:.0f}", textposition="outside", marker_line_width=0)
        fig1 = chart_layout(fig1, "")
        fig1.update_layout(showlegend=False)
        st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})

    # ──────────────────────────────────────────
    # TOP RIGHT:  3D-looking Area chart – macro averages by group
    # ──────────────────────────────────────────
    with r1c2:
        st.markdown("<div class='chart-title'>📊 Avg Macronutrients by Group</div>", unsafe_allow_html=True)
        macro_grp = df.groupby("Group")[["Protein", "Carbohydrates", "Fat"]].mean().reset_index()

        fig2 = go.Figure()
        colors_area = [("#0a5fa3", "rgba(10,95,163,0.15)"),
                       ("#2196e0", "rgba(33,150,224,0.12)"),
                       ("#85cef7", "rgba(133,206,247,0.10)")]
        for col_name, (line_c, fill_c) in zip(["Protein", "Carbohydrates", "Fat"], colors_area):
            fig2.add_trace(go.Scatter(
                x=macro_grp["Group"], y=macro_grp[col_name],
                mode="lines+markers",
                name=col_name,
                fill="tozeroy",
                line=dict(color=line_c, width=2.5),
                fillcolor=fill_c,
                marker=dict(size=7, color=line_c),
            ))
        fig2 = chart_layout(fig2, "")
        fig2.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ──────────────────────────────────────────
    # BOTTOM LEFT:  Donut chart – macro caloric split
    # ──────────────────────────────────────────
    with r2c1:
        st.markdown("<div class='chart-title'>🥧 Macronutrient Caloric Split</div>", unsafe_allow_html=True)
        prot_kcal = df["Protein"].mean()        * 4
        carb_kcal = df["Carbohydrates"].mean()  * 4
        fat_kcal  = df["Fat"].mean()            * 9

        fig3 = go.Figure(go.Pie(
            labels=["Protein", "Carbohydrates", "Fat"],
            values=[prot_kcal, carb_kcal, fat_kcal],
            hole=0.45,
            marker=dict(colors=["#0a5fa3", "#2196e0", "#b8e3fc"],
                        line=dict(color="#ffffff", width=2)),
            textinfo="percent+label",
            textfont=dict(size=12),
        ))
        fig3.update_layout(
            title=dict(text="", font=dict(size=14, color=TEXT_COLOR)),
            template=CHART_TEMPLATE,
            paper_bgcolor="#ffffff",
            margin=dict(t=10, b=10, l=20, r=20),
            height=CHART_H,
            showlegend=True,
            legend=dict(orientation="v", x=0.82, y=0.5,
                        font=dict(size=12, color=TEXT_COLOR)),
        )
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # ──────────────────────────────────────────
    # BOTTOM RIGHT:  Line chart – Avg Nutrition Density per group
    # ──────────────────────────────────────────
    with r2c2:
        st.markdown("<div class='chart-title'>⭐ Avg Nutrition Density by Group</div>", unsafe_allow_html=True)
        nd_grp = (
            df.groupby("Group")["Nutrition Density"]
            .mean()
            .reset_index()
            .rename(columns={"Nutrition Density": "Avg ND"})
        )

        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=nd_grp["Group"], y=nd_grp["Avg ND"],
            mode="lines+markers+text",
            line=dict(color="#0a5fa3", width=3),
            marker=dict(size=10, color="#0a5fa3",
                        line=dict(color="#ffffff", width=2)),
            text=[f"{v:.1f}" for v in nd_grp["Avg ND"]],
            textposition="top center",
            textfont=dict(size=11, color="#0a3d6b"),
            fill="tozeroy",
            fillcolor="rgba(10,95,163,0.08)",
        ))
        fig4 = chart_layout(fig4, "")
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
