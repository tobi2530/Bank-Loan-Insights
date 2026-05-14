import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bank Loan Insights",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Background */
    .stApp { background-color: #0f1117; color: #e0e0e0; }
    section[data-testid="stSidebar"] { background-color: #1a1d27; }

    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #1e2235, #252a3d);
        border: 1px solid #2e3354;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        margin-bottom: 4px;
    }
    .kpi-label { font-size: 12px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
    .kpi-value { font-size: 26px; font-weight: 700; color: #00d4ff; }
    .kpi-sub   { font-size: 12px; color: #6272a4; margin-top: 4px; }

    /* Good/Bad loan cards */
    .good-card { background: linear-gradient(135deg, #0d2b1a, #0f3520); border: 1px solid #1a6b3a; border-radius:12px; padding:18px; text-align:center; }
    .bad-card  { background: linear-gradient(135deg, #2b0d0d, #350f0f); border: 1px solid #6b1a1a; border-radius:12px; padding:18px; text-align:center; }
    .good-val  { font-size:28px; font-weight:700; color:#00e676; }
    .bad-val   { font-size:28px; font-weight:700; color:#ff5252; }

    /* Section header */
    .section-header {
        font-size: 17px; font-weight: 600; color: #cdd6f4;
        border-left: 4px solid #00d4ff; padding-left: 10px;
        margin: 20px 0 12px 0;
    }

    /* Sidebar label */
    .sidebar-title { font-size:18px; font-weight:700; color:#00d4ff; margin-bottom:12px; }

    h1 { color: #cdd6f4 !important; }
    .stSelectbox label, .stMultiSelect label { color: #8892b0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
BASE = os.path.dirname(__file__)

@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE, "data", "financial_loan.csv"))
    df["issue_date"]          = pd.to_datetime(df["issue_date"],          errors="coerce")
    df["last_payment_date"]   = pd.to_datetime(df["last_payment_date"],   errors="coerce")
    df["last_credit_pull_date"] = pd.to_datetime(df["last_credit_pull_date"], errors="coerce")
    df["int_rate_pct"]  = df["int_rate"] * 100
    df["dti_pct"]       = df["dti"] * 100
    df["is_good_loan"]  = df["loan_status"].isin(["Fully Paid", "Current"])
    df["issue_month"]   = df["issue_date"].dt.to_period("M").astype(str)
    df["issue_year"]    = df["issue_date"].dt.year
    return df

df_raw = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🏦 Bank Loan Insights</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("**Filters**")
    loan_status_options = ["All"] + sorted(df_raw["loan_status"].dropna().unique().tolist())
    sel_status = st.selectbox("Loan Status", loan_status_options)

    grade_options = sorted(df_raw["grade"].dropna().unique().tolist())
    sel_grades = st.multiselect("Grade", grade_options, default=grade_options)

    term_options = df_raw["term"].dropna().unique().tolist()
    sel_terms = st.multiselect("Term", term_options, default=term_options)

    purpose_options = sorted(df_raw["purpose"].dropna().unique().tolist())
    sel_purposes = st.multiselect("Purpose", purpose_options, default=purpose_options)

    year_min = int(df_raw["issue_year"].min())
    year_max = int(df_raw["issue_year"].max())
    if year_min == year_max:
        sel_years = (year_min, year_max)
        st.caption(f"📅 Issue Year: {year_min}")
    else:
        sel_years = st.slider("Issue Year", year_min, year_max, (year_min, year_max))

    st.markdown("---")
    st.caption(f"📊 Dataset: {len(df_raw):,} records")

# ── Apply filters ─────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_status != "All":
    df = df[df["loan_status"] == sel_status]
if sel_grades:
    df = df[df["grade"].isin(sel_grades)]
if sel_terms:
    df = df[df["term"].isin(sel_terms)]
if sel_purposes:
    df = df[df["purpose"].isin(sel_purposes)]
df = df[df["issue_year"].between(*sel_years)]

# ── Plotly theme helper ───────────────────────────────────────────────────────
DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#c6cef0", size=12),
    margin=dict(t=30, b=10, l=10, r=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#c6cef0")),
    xaxis=dict(gridcolor="#2a2e45", zerolinecolor="#2a2e45"),
    yaxis=dict(gridcolor="#2a2e45", zerolinecolor="#2a2e45"),
)

COLOR_GOOD = "#00e676"
COLOR_BAD  = "#ff5252"
COLOR_CURR = "#ffab40"
PALETTE    = px.colors.qualitative.Pastel

# ── Header ────────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 9])
with col_logo:
    logo_path = os.path.join(BASE, "assets", "bank_logo.jpg")
    if os.path.exists(logo_path):
        st.image(logo_path, width=60)
with col_title:
    st.markdown("## 🏦 Advanced Bank Loan Insights Dashboard")
    st.caption(f"Filtered records: **{len(df):,}** of {len(df_raw):,}")

# ── TABS ──────────────────────────────────────────────────────────────────────
tab_summary, tab_overview, tab_details = st.tabs(["📊 Summary", "📈 Overview", "🔍 Details"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 – SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════
with tab_summary:

    # ── KPI row ───────────────────────────────────────────────────────────────
    total_apps     = len(df)
    total_funded   = df["loan_amount"].sum()
    total_received = df["total_payment"].sum()
    avg_int        = df["int_rate_pct"].mean()
    avg_dti        = df["dti_pct"].mean()

    k1, k2, k3, k4, k5 = st.columns(5)
    for col, label, val, sub in [
        (k1, "Total Applications",    f"{total_apps:,}",         "loan records"),
        (k2, "Total Funded Amount",   f"${total_funded/1e6:.2f}M","sum of loan amounts"),
        (k3, "Total Amount Received", f"${total_received/1e6:.2f}M","total payments"),
        (k4, "Avg Interest Rate",     f"{avg_int:.2f}%",          "across all loans"),
        (k5, "Avg DTI",               f"{avg_dti:.2f}%",          "debt-to-income ratio"),
    ]:
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">Good Loan vs Bad Loan</div>', unsafe_allow_html=True)

    good = df[df["is_good_loan"]]
    bad  = df[~df["is_good_loan"]]
    g_pct = len(good)/len(df)*100 if len(df) else 0
    b_pct = len(bad)/len(df)*100  if len(df) else 0

    g1, g2, g3, b1, b2, b3 = st.columns(6)
    g1.markdown(f'<div class="good-card"><div class="kpi-label">Good Loan %</div><div class="good-val">{g_pct:.1f}%</div></div>', unsafe_allow_html=True)
    g2.markdown(f'<div class="good-card"><div class="kpi-label">Good Applications</div><div class="good-val">{len(good):,}</div></div>', unsafe_allow_html=True)
    g3.markdown(f'<div class="good-card"><div class="kpi-label">Good Funded</div><div class="good-val">${good["loan_amount"].sum()/1e6:.2f}M</div></div>', unsafe_allow_html=True)
    b1.markdown(f'<div class="bad-card"><div class="kpi-label">Bad Loan %</div><div class="bad-val">{b_pct:.1f}%</div></div>', unsafe_allow_html=True)
    b2.markdown(f'<div class="bad-card"><div class="kpi-label">Bad Applications</div><div class="bad-val">{len(bad):,}</div></div>', unsafe_allow_html=True)
    b3.markdown(f'<div class="bad-card"><div class="kpi-label">Bad Funded</div><div class="bad-val">${bad["loan_amount"].sum()/1e6:.2f}M</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Loan Status Breakdown</div>', unsafe_allow_html=True)

    sc1, sc2 = st.columns([1, 2])

    with sc1:
        status_df = df.groupby("loan_status").agg(
            Applications=("id","count"),
            Funded=("loan_amount","sum"),
            Received=("total_payment","sum"),
        ).reset_index()
        status_df["Funded"]   = (status_df["Funded"]/1e6).round(2)
        status_df["Received"] = (status_df["Received"]/1e6).round(2)
        status_df.rename(columns={"Funded":"Funded ($M)","Received":"Received ($M)"}, inplace=True)
        st.dataframe(status_df.set_index("loan_status"), use_container_width=True)

    with sc2:
        color_map = {"Fully Paid": COLOR_GOOD, "Charged Off": COLOR_BAD, "Current": COLOR_CURR}
        fig_donut = px.pie(
            status_df, names="loan_status", values="Applications",
            hole=0.55, color="loan_status", color_discrete_map=color_map,
        )
        fig_donut.update_layout(**DARK_LAYOUT, showlegend=True)
        fig_donut.update_traces(textfont_color="#ffffff")
        st.plotly_chart(fig_donut, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 – OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab_overview:

    # Monthly trend
    st.markdown('<div class="section-header">Monthly Loan Applications Trend</div>', unsafe_allow_html=True)
    monthly = df.groupby("issue_month").agg(
        Applications=("id","count"), FundedM=("loan_amount","sum")
    ).reset_index()
    monthly["FundedM"] = monthly["FundedM"] / 1e6
    monthly = monthly.sort_values("issue_month")

    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(go.Bar(x=monthly["issue_month"], y=monthly["Applications"],
                                name="Applications", marker_color="#00d4ff", opacity=0.7), secondary_y=False)
    fig_trend.add_trace(go.Scatter(x=monthly["issue_month"], y=monthly["FundedM"],
                                   name="Funded ($M)", line=dict(color="#ffab40", width=2),
                                   mode="lines+markers"), secondary_y=True)
    fig_trend.update_layout(**DARK_LAYOUT)
    fig_trend.update_yaxes(title_text="Applications", secondary_y=False, gridcolor="#2a2e45")
    fig_trend.update_yaxes(title_text="Funded ($M)", secondary_y=True, gridcolor="#2a2e45")
    st.plotly_chart(fig_trend, use_container_width=True)

    row1_l, row1_r = st.columns(2)

    with row1_l:
        st.markdown('<div class="section-header">Loans by Grade</div>', unsafe_allow_html=True)
        grade_df = df.groupby(["grade","is_good_loan"])["id"].count().reset_index()
        grade_df["Status"] = grade_df["is_good_loan"].map({True:"Good Loan", False:"Bad Loan"})
        fig_grade = px.bar(grade_df, x="grade", y="id", color="Status",
                           color_discrete_map={"Good Loan": COLOR_GOOD, "Bad Loan": COLOR_BAD},
                           barmode="stack")
        fig_grade.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_grade, use_container_width=True)

    with row1_r:
        st.markdown('<div class="section-header">Loan Purpose Distribution</div>', unsafe_allow_html=True)
        purpose_df = df.groupby("purpose")["loan_amount"].sum().reset_index().sort_values("loan_amount", ascending=True).tail(10)
        fig_purpose = px.bar(purpose_df, x="loan_amount", y="purpose", orientation="h",
                             color="loan_amount", color_continuous_scale="Blues")
        fig_purpose.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_purpose, use_container_width=True)

    row2_l, row2_r = st.columns(2)

    with row2_l:
        st.markdown('<div class="section-header">Loan Term Split</div>', unsafe_allow_html=True)
        term_df = df["term"].value_counts().reset_index()
        term_df.columns = ["term","count"]
        fig_term = px.pie(term_df, names="term", values="count", hole=0.5,
                          color_discrete_sequence=["#00d4ff","#ff79c6"])
        fig_term.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_term, use_container_width=True)

    with row2_r:
        st.markdown('<div class="section-header">Home Ownership vs Loan Amount</div>', unsafe_allow_html=True)
        home_df = df.groupby("home_ownership")["loan_amount"].mean().reset_index().sort_values("loan_amount", ascending=False)
        fig_home = px.bar(home_df, x="home_ownership", y="loan_amount",
                          color="loan_amount", color_continuous_scale="Teal")
        fig_home.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_home, use_container_width=True)

    # State map
    st.markdown('<div class="section-header">Loan Applications by State</div>', unsafe_allow_html=True)
    state_df = df.groupby("address_state").agg(Applications=("id","count"), FundedM=("loan_amount","sum")).reset_index()
    state_df["FundedM"] = (state_df["FundedM"]/1e6).round(2)
    fig_map = px.choropleth(
        state_df, locations="address_state", locationmode="USA-states",
        color="Applications", scope="usa",
        color_continuous_scale="Blues",
        hover_data={"FundedM": True, "Applications": True},
        labels={"FundedM": "Funded ($M)"},
    )
    fig_map.update_layout(paper_bgcolor="rgba(0,0,0,0)", geo=dict(bgcolor="rgba(0,0,0,0)"),
                           font=dict(color="#c6cef0"), margin=dict(t=10,b=10,l=0,r=0))
    st.plotly_chart(fig_map, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 – DETAILS
# ═══════════════════════════════════════════════════════════════════════════════
with tab_details:

    row1_l, row1_r = st.columns(2)

    with row1_l:
        st.markdown('<div class="section-header">Interest Rate Distribution</div>', unsafe_allow_html=True)
        fig_int = px.histogram(df, x="int_rate_pct", nbins=40,
                               color="is_good_loan",
                               color_discrete_map={True: COLOR_GOOD, False: COLOR_BAD},
                               labels={"int_rate_pct":"Interest Rate (%)","is_good_loan":"Good Loan"},
                               barmode="overlay", opacity=0.7)
        fig_int.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_int, use_container_width=True)

    with row1_r:
        st.markdown('<div class="section-header">DTI Distribution</div>', unsafe_allow_html=True)
        fig_dti = px.histogram(df, x="dti_pct", nbins=40,
                               color="is_good_loan",
                               color_discrete_map={True: COLOR_GOOD, False: COLOR_BAD},
                               labels={"dti_pct":"DTI (%)","is_good_loan":"Good Loan"},
                               barmode="overlay", opacity=0.7)
        fig_dti.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_dti, use_container_width=True)

    row2_l, row2_r = st.columns(2)

    with row2_l:
        st.markdown('<div class="section-header">Loan Amount vs Interest Rate</div>', unsafe_allow_html=True)
        sample = df.sample(min(2000, len(df)), random_state=42)
        fig_scatter = px.scatter(sample, x="loan_amount", y="int_rate_pct",
                                 color="grade", size="dti_pct",
                                 labels={"loan_amount":"Loan Amount ($)","int_rate_pct":"Interest Rate (%)"},
                                 color_discrete_sequence=PALETTE,
                                 opacity=0.7)
        fig_scatter.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_scatter, use_container_width=True)

    with row2_r:
        st.markdown('<div class="section-header">Avg Metrics by Grade</div>', unsafe_allow_html=True)
        grade_metrics = df.groupby("grade").agg(
            Avg_Int_Rate=("int_rate_pct","mean"),
            Avg_DTI=("dti_pct","mean"),
            Avg_Loan=("loan_amount","mean"),
        ).reset_index()
        fig_radar = go.Figure()
        for _, row_g in grade_metrics.iterrows():
            fig_radar.add_trace(go.Bar(
                name=row_g["grade"],
                x=["Avg Int Rate","Avg DTI","Avg Loan/1000"],
                y=[row_g["Avg_Int_Rate"], row_g["Avg_DTI"], row_g["Avg_Loan"]/1000],
            ))
        fig_radar.update_layout(**DARK_LAYOUT, barmode="group")
        st.plotly_chart(fig_radar, use_container_width=True)

    row3_l, row3_r = st.columns(2)

    with row3_l:
        st.markdown('<div class="section-header">Employment Length vs Loan Amount</div>', unsafe_allow_html=True)
        emp_df = df.groupby("emp_length")["loan_amount"].mean().reset_index().sort_values("loan_amount", ascending=False)
        fig_emp = px.bar(emp_df, x="emp_length", y="loan_amount",
                         color="loan_amount", color_continuous_scale="Viridis",
                         labels={"loan_amount":"Avg Loan Amount","emp_length":"Employment Length"})
        fig_emp.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_emp, use_container_width=True)

    with row3_r:
        st.markdown('<div class="section-header">Verification Status Breakdown</div>', unsafe_allow_html=True)
        ver_df = df.groupby(["verification_status","is_good_loan"])["id"].count().reset_index()
        ver_df["Status"] = ver_df["is_good_loan"].map({True:"Good","False":"Bad"})
        fig_ver = px.bar(ver_df, x="verification_status", y="id",
                         color="is_good_loan",
                         color_discrete_map={True: COLOR_GOOD, False: COLOR_BAD},
                         barmode="group",
                         labels={"id":"Count","is_good_loan":"Good Loan"})
        fig_ver.update_layout(**DARK_LAYOUT)
        st.plotly_chart(fig_ver, use_container_width=True)

    # Raw data table
    st.markdown('<div class="section-header">Raw Data Explorer</div>', unsafe_allow_html=True)
    show_cols = ["id","loan_status","loan_amount","int_rate_pct","dti_pct","grade","purpose","term","emp_length","home_ownership","address_state","issue_date","annual_income"]
    st.dataframe(df[show_cols].head(500), use_container_width=True, height=320)

    # Download
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Filtered Data (CSV)", csv, "filtered_bank_loans.csv", "text/csv")
