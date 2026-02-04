# app.py
import streamlit as st
import pandas as pd
import altair as alt
from config import *
from models import CompanyProfile, CostStructure, BaselineMetrics
from calculations import calculate_roi
from recommendations import generate_recommendations, generate_roadmap
from pdf_generator import create_pdf
from utils import load_css, format_currency, show_branding

st.set_page_config(page_title="AI ROI Calculator", layout="wide")
load_css()

if 'step' not in st.session_state: st.session_state.step = 1
if 'profile' not in st.session_state: st.session_state.profile = CompanyProfile()
if 'costs' not in st.session_state: st.session_state.costs = CostStructure()
if 'metrics' not in st.session_state: st.session_state.metrics = BaselineMetrics()

st.sidebar.title("Kapture CX")
st.sidebar.info("AI ROI Calculator")
risk_tolerance = st.sidebar.select_slider("Strategy Profile", options=RISK_PROFILES, value="Base")
st.sidebar.caption(BRANDING_FOOTER) 

def next_step(): st.session_state.step += 1
def prev_step(): st.session_state.step -= 1

if st.session_state.step == 1:
    st.header("AI ROI Calculator")
    st.subheader("Step 1: Operational Scale")
    
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.profile.industry = st.selectbox("Industry", INDUSTRIES)
        # BINDING DIRECTLY TO SESSION STATE VARIABLE FOR PERSISTENCE
        st.session_state.profile.monthly_tickets = st.number_input(
            "Monthly Ticket Volume", 
            value=st.session_state.profile.monthly_tickets, # PERSISTENCE FIX
            step=1000, format="%d"
        )
    with col2:
        st.markdown("**Why this matters:**")
        st.info("We use your industry benchmarks to estimate complexity and automation potential.")
    if st.button("Next: Cost Baseline"): next_step()

elif st.session_state.step == 2:
    st.header("Step 2: Cost Baseline")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Human Capital")
        st.session_state.costs.num_agents = st.number_input(
            "Total Agent Count (Seats)", 
            value=st.session_state.costs.num_agents, # PERSISTENCE FIX
            step=5, format="%d"
        )
        st.session_state.costs.agent_monthly_cost = st.number_input(
            "Avg Agent Cost/Month (₹)", 
            value=st.session_state.costs.agent_monthly_cost, # PERSISTENCE FIX
            step=1000, format="%d"
        )
        st.session_state.costs.qa_team_size = st.number_input(
            "QA Team Size", 
            value=st.session_state.costs.qa_team_size, # PERSISTENCE FIX
            format="%d"
        )
        st.session_state.costs.qa_monthly_cost = st.number_input(
            "QA Specialist Cost/Month (₹)", 
            value=st.session_state.costs.qa_monthly_cost, # PERSISTENCE FIX
            step=1000, format="%d"
        )
    with col2:
        st.subheader("Efficiency Metrics")
        st.session_state.metrics.aht_minutes = st.number_input(
            "Average Handle Time (mins)", 
            value=st.session_state.metrics.aht_minutes
        )
    
    c1, c2 = st.columns([1,1])
    with c1: st.button("Back", on_click=prev_step)
    with c2: st.button("Next: Solution Selection", on_click=next_step)

elif st.session_state.step == 3:
    st.header("Step 3: Strategic Solutions")
    st.markdown("Select the AI capabilities to deploy:")
    
    if 'selected_products' not in st.session_state: st.session_state.selected_products = ["AI Voice Agents", "Agent Co-Pilot"]
    
    cols = st.columns(2)
    new_selection = []
    for i, product in enumerate(AI_PRODUCTS):
        is_checked = product in st.session_state.selected_products
        if cols[i % 2].checkbox(product, value=is_checked):
            new_selection.append(product)
            
    st.session_state.selected_products = new_selection
    
    st.divider()
    st.markdown("### AI Analysis")
    recs = generate_recommendations(st.session_state.profile, st.session_state.costs, st.session_state.metrics)
    for rec in recs: st.success(f"**Opportunity:** {rec['reason']}")
    
    c1, c2 = st.columns([1,1])
    with c1: st.button("Back", on_click=prev_step)
    with c2: st.button("Run Financial Model", on_click=next_step)

elif st.session_state.step == 4:
    st.header("Strategic Value Analysis")
    
    roi_data = calculate_roi(st.session_state.profile, st.session_state.costs, st.session_state.metrics, st.session_state.selected_products, risk_tolerance)
    kapture_cost = st.number_input("Investment: Kapture Annual License (₹)", value=500000, step=50000, format="%d")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Net Annual Benefit", format_currency(roi_data["summary"]["total_annual"] - kapture_cost))
    m2.metric("Monthly OpEx Saved", format_currency(roi_data["summary"]["total_monthly"]))
    m3.metric("Headcount Equivalent", f"{roi_data['summary']['fte_equivalent']:.1f} FTEs", delta="Capacity Added")
    m4.metric("Cost of Inaction", format_currency(roi_data["summary"]["total_monthly"]), delta="- Per Month Delayed", delta_color="inverse")

    st.divider()
    
    # ROW 1
    g1, g2 = st.columns([2, 1])
    with g1:
        st.subheader("Cash Flow Trajectory (J-Curve)")
        months = list(range(13))
        cumulative_values = []
        current_val = -kapture_cost
        monthly_gain = roi_data["summary"]["total_monthly"]
        for m in months:
            cumulative_values.append(current_val)
            if m > 0: current_val += monthly_gain
        chart_data = pd.DataFrame({"Month": months, "Cumulative Value (₹)": cumulative_values})
        line = alt.Chart(chart_data).mark_line(color='#00e676', strokeWidth=4).encode(
            x=alt.X('Month', axis=alt.Axis(tickMinStep=1)),
            y='Cumulative Value (₹)',
            tooltip=['Month', 'Cumulative Value (₹)']
        )
        zero_rule = alt.Chart(pd.DataFrame({'y': [0]})).mark_rule(color='white', strokeDash=[5,5]).encode(y='y')
        st.altair_chart((line + zero_rule).interactive(), use_container_width=True)

    with g2:
        st.subheader("Value Source")
        savings_df = pd.DataFrame([
            {"Source": k, "Value": v["monthly"] * 12} 
            for k, v in roi_data["buckets"].items() if v["monthly"] > 0
        ])
        if not savings_df.empty:
            base = alt.Chart(savings_df).encode(theta=alt.Theta("Value", stack=True))
            pie = base.mark_arc(innerRadius=50).encode(
                color=alt.Color("Source", legend=alt.Legend(orient="bottom")),
                tooltip=["Source", "Value"]
            )
            text = base.mark_text(radius=100).encode(
                text=alt.Text("Value", format=",.0f"),
                color=alt.value("white")
            )
            st.altair_chart(pie + text, use_container_width=True)

    st.divider()

    # ROW 2
    f_col, hc_col = st.columns(2)
    with f_col:
        st.subheader("Workload Funnel")
        f_data = pd.DataFrame([
            {"Stage": "Total Volume", "Count": roi_data['funnel']['total']},
            {"Stage": "AI Resolved", "Count": roi_data['funnel']['deflected']},
            {"Stage": "Human Workload", "Count": roi_data['funnel']['human']}
        ])
        funnel_chart = alt.Chart(f_data).mark_bar().encode(
            x='Count',
            y=alt.Y('Stage', sort=['Total Volume', 'Human Workload', 'AI Resolved']),
            color=alt.Color('Stage', scale=alt.Scale(domain=['Total Volume', 'AI Resolved', 'Human Workload'], range=['#808080', '#2ca02c', '#d62728'])),
            tooltip=['Stage', 'Count']
        )
        text = funnel_chart.mark_text(align='left', dx=2).encode(text='Count')
        st.altair_chart(funnel_chart + text, use_container_width=True)

    with hc_col:
        st.subheader("Headcount Scale")
        years = [0, 1, 2, 3]
        growth_rate = 0.15
        start_agents = st.session_state.costs.num_agents
        hc_linear = [start_agents * ((1 + growth_rate) ** y) for y in years]
        ai_impact = 0.20
        hc_ai = [start_agents * ((1 + (growth_rate * (1-ai_impact))) ** y) for y in years]
        hc_df = pd.DataFrame({
            "Year": years * 2,
            "Agents Needed": hc_linear + hc_ai,
            "Type": ["Without AI"] * 4 + ["With Kapture AI"] * 4
        })
        hc_chart = alt.Chart(hc_df).mark_line(point=True).encode(
            x=alt.X('Year', axis=alt.Axis(tickMinStep=1)),
            y='Agents Needed',
            color='Type',
            strokeDash='Type'
        ).properties(height=250)
        st.altair_chart(hc_chart, use_container_width=True)

    st.divider()

    # ROW 3
    st.subheader("Operational Efficiency Impact")
    cpt_col, _ = st.columns([1,1])
    with cpt_col:
        monthly_license = kapture_cost / 12
        monthly_savings = roi_data["summary"]["total_monthly"]
        net_savings = monthly_savings - monthly_license
        cpt_reduction = net_savings / st.session_state.profile.monthly_tickets if st.session_state.profile.monthly_tickets > 0 else 0
        cpt_before = roi_data["metrics"]["cpt_before"]
        cpt_after = max(0, cpt_before - cpt_reduction)
        cpt_data = pd.DataFrame({
            "Scenario": ["Before AI", "After AI"],
            "Cost Per Ticket": [cpt_before, cpt_after]
        })
        cpt_chart = alt.Chart(cpt_data).mark_bar().encode(
            x='Scenario',
            y='Cost Per Ticket',
            color=alt.Color('Scenario', scale=alt.Scale(domain=['Before AI', 'After AI'], range=['#ff4b4b', '#00e676'])),
            tooltip=['Scenario', 'Cost Per Ticket']
        ).properties(height=250)
        text = cpt_chart.mark_text(align='center', baseline='bottom', dy=-5, color='white').encode(text=alt.Text('Cost Per Ticket', format=',.1f'))
        st.altair_chart(cpt_chart + text, use_container_width=True)

    roadmap = generate_roadmap()
    col_pdf, col_reset = st.columns([3, 1])
    with col_pdf:
        pdf_file = create_pdf(st.session_state.profile, st.session_state.costs, roi_data, roadmap, kapture_cost)
        st.download_button("📄 Download Strategic Memo (PDF)", pdf_file, "Kapture_Strategic_Analysis.pdf", "application/pdf")
    with col_reset:
        if st.button("Reset Analysis"):
            st.session_state.step = 1
            st.experimental_rerun()

show_branding()
