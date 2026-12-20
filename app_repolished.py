import math
from datetime import date

import pandas as pd
import streamlit as st


# ============================================================
# SMALL BUSINESS PROFITABILITY AND BREAK-EVEN ANALYSIS SYSTEM
# Version 1.2 | Single-file Streamlit application
# ============================================================

st.set_page_config(
    page_title="Small Business Profitability System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- DESIGN ---------------------------

st.markdown(
    """
    <style>
        .stApp { background: #f5f7fb; }
        [data-testid="stSidebar"] { background: #102b52; }
        [data-testid="stSidebar"] * { color: #ffffff !important; }
        .main-title {
            color: #102b52; font-size: 2rem; font-weight: 800;
            letter-spacing: -0.7px; margin-bottom: 0;
        }
        .sub-title { color: #667085; margin-top: 3px; margin-bottom: 22px; }
        .metric-card {
            background: white; border: 1px solid #e7ebf2;
            border-radius: 14px; padding: 17px 18px;
            min-height: 112px; box-shadow: 0 2px 8px rgba(16,43,82,.04);
        }
        .metric-label { color: #667085; font-size: .85rem; margin-bottom: 8px; }
        .metric-value { color: #123c78; font-size: 1.65rem; font-weight: 800; }
        .metric-note { color: #7b8494; font-size: .76rem; margin-top: 5px; }
        .section-card {
            background: white; border: 1px solid #e7ebf2;
            border-radius: 14px; padding: 18px; margin-bottom: 12px;
        }
        .blue-panel {
            background: linear-gradient(135deg, #0756c9, #3488f5);
            color: white; border-radius: 16px; padding: 22px;
        }
        .blue-panel h3, .blue-panel p { color: white !important; }
        .small-muted { color: #667085; font-size: .85rem; }
        div[data-testid="stMetric"] {
            background: white; border: 1px solid #e7ebf2;
            padding: 14px; border-radius: 12px;
        }
        .stButton button, .stDownloadButton button {
            border-radius: 9px; font-weight: 650;
        }
        h1, h2, h3 { color: #102b52; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------- CALCULATION FUNCTIONS ----------------------

def money(value):
    """Format a number as Philippine pesos."""
    return f"₱{value:,.2f}"


def calculate_business(price, variable_cost, fixed_expenses, quantity):
    """Calculate the main profitability measures for a business."""
    revenue = price * quantity
    total_variable_cost = variable_cost * quantity
    total_expenses = total_variable_cost + fixed_expenses
    profit = revenue - total_expenses
    margin = (profit / revenue * 100) if revenue > 0 else 0.0
    contribution = price - variable_cost

    if contribution > 0:
        break_even = math.ceil(fixed_expenses / contribution)
        break_even_status = "Break-even quantity available"
    elif fixed_expenses == 0 and contribution == 0:
        break_even = 0
        break_even_status = "No fixed expenses; contribution is zero"
    else:
        break_even = None
        break_even_status = "Break-even cannot be achieved with these inputs"

    if profit > 0:
        status = "Profitable"
    elif profit < 0:
        status = "Operating at a loss"
    else:
        status = "At break-even"

    return {
        "revenue": revenue,
        "variable_cost_total": total_variable_cost,
        "fixed_expenses": fixed_expenses,
        "total_expenses": total_expenses,
        "profit": profit,
        "margin": margin,
        "contribution": contribution,
        "break_even": break_even,
        "break_even_status": break_even_status,
        "status": status,
    }


def calculate_target_sales(price, variable_cost, fixed_expenses, target_profit):
    """Calculate units needed to reach a target profit."""
    contribution = price - variable_cost
    if contribution <= 0:
        return None
    return math.ceil((fixed_expenses + target_profit) / contribution)


def make_report(data, scenario, target_profit, target_units):
    """Build a plain-text report for download."""
    lines = [
        "SMALL BUSINESS PROFITABILITY AND BREAK-EVEN ANALYSIS SYSTEM",
        "Business Analysis Report",
        f"Generated: {date.today().isoformat()}",
        "",
        "CURRENT BUSINESS INPUTS",
        f"Selling price per unit: {money(data['price'])}",
        f"Variable cost per unit: {money(data['variable_cost'])}",
        f"Fixed expenses: {money(data['fixed_expenses'])}",
        f"Expected sales quantity: {data['quantity']:,} units",
        "",
        "PROFITABILITY RESULTS",
        f"Total revenue: {money(data['revenue'])}",
        f"Total variable costs: {money(data['variable_cost_total'])}",
        f"Fixed expenses: {money(data['fixed_expenses'])}",
        f"Total expenses: {money(data['total_expenses'])}",
        f"Net profit/loss: {money(data['profit'])}",
        f"Profit margin: {data['margin']:.2f}%",
        f"Contribution margin per unit: {money(data['contribution'])}",
        f"Business status: {data['status']}",
        f"Break-even quantity: {data['break_even'] if data['break_even'] is not None else 'Not achievable'}",
        "",
        "WHAT-IF ANALYSIS",
        f"Proposed selling price: {money(scenario['price'])}",
        f"Proposed variable cost: {money(scenario['variable_cost'])}",
        f"Proposed expected sales: {scenario['quantity']:,} units",
        f"Fixed expenses used for both setups: {money(scenario['fixed_expenses'])}",
        f"Proposed projected profit/loss: {money(scenario['profit'])}",
        f"Profit difference: {money(scenario['profit'] - data['profit'])}",
        "",
        "TARGET PROFIT PLANNER",
        f"Desired target profit: {money(target_profit)}",
        f"Required sales quantity: {target_units if target_units is not None else 'Not achievable'}",
        "",
        "Note: Results depend on the accuracy of user-provided inputs.",
        "This tool supports basic planning and is not a complete accounting system.",
    ]
    return "\n".join(lines)


# ---------------------- SESSION STATE ----------------------

defaults = {
    "business_name": "Sample Printing Shop",
    "selling_price": 5.0,
    "variable_cost": 2.0,
    "fixed_expenses": 3000.0,
    "expected_quantity": 2000,
    "scenario_price": 5.5,
    "scenario_cost": 2.0,
    "scenario_quantity": 2000,
    "target_profit": 5000.0,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------------- SIDEBAR / NAVIGATION ----------------------

with st.sidebar:
    st.markdown("## 📊 Small Business")
    st.caption("PROFITABILITY ANALYSIS SYSTEM")
    st.markdown("---")
    page = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Business Calculator",
            "What-if Analysis",
            "Target Profit Planner",
            "Business Summary",
        ],
        label_visibility="visible",
    )
    st.markdown("---")
    st.caption("Python + Streamlit")
    st.caption("Version 1.2")


# ---------------------- SHARED CURRENT CALCULATIONS ----------------------

current = calculate_business(
    st.session_state.selling_price,
    st.session_state.variable_cost,
    st.session_state.fixed_expenses,
    st.session_state.expected_quantity,
)

scenario = calculate_business(
    st.session_state.scenario_price,
    st.session_state.scenario_cost,
    st.session_state.fixed_expenses,
    st.session_state.scenario_quantity,
)

target_units = calculate_target_sales(
    st.session_state.selling_price,
    st.session_state.variable_cost,
    st.session_state.fixed_expenses,
    st.session_state.target_profit,
)


# ---------------------- REUSABLE DISPLAY FUNCTIONS ----------------------

def page_header(title, subtitle):
    st.markdown(f'<div class="main-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-title">{subtitle}</div>', unsafe_allow_html=True)


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_message(data):
    if data["status"] == "Profitable":
        st.success("✓ Profitable: expected revenue is greater than total expenses.")
    elif data["status"] == "At break-even":
        st.info("● At break-even: expected revenue equals total expenses.")
    else:
        st.error("✕ Operating at a loss: expected revenue is lower than total expenses.")


# ============================================================
# PAGE 1: DASHBOARD
# ============================================================

if page == "Dashboard":
    page_header(
        "Dashboard Overview",
        f"Welcome! Here's the current business performance for {st.session_state.business_name}.",
    )

    st.caption("The dashboard reflects the current values entered in the Business Calculator.")

    cols = st.columns(4)
    cards = [
        ("Total Revenue", money(current["revenue"]), "Selling price × expected sales"),
        ("Total Expenses", money(current["total_expenses"]), "Variable costs + fixed expenses"),
        ("Net Profit / Loss", money(current["profit"]), current["status"]),
        ("Profit Margin", f"{current['margin']:.2f}%", "Net profit ÷ revenue × 100"),
    ]
    for col, item in zip(cols, cards):
        with col:
            metric_card(*item)

    st.write("")
    left, right = st.columns([1.8, 1])

    with left:
        st.markdown("### Financial Overview")
        chart_data = pd.DataFrame(
            {
                "Amount (₱)": [
                    current["revenue"],
                    current["total_expenses"],
                    max(current["profit"], 0),
                ]
            },
            index=["Revenue", "Expenses", "Profit"],
        )
        st.bar_chart(chart_data, height=300)
        st.caption("Comparison of the current calculated financial figures. Negative profit is shown in the result cards.")

    with right:
        st.markdown("### Business Status")
        status_message(current)
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**Break-even quantity**")
        if current["break_even"] is None:
            st.warning(current["break_even_status"])
        else:
            st.markdown(f"## {current['break_even']:,} units")
            st.caption("Minimum whole units required to cover fixed expenses.")
        st.markdown("---")
        st.markdown("**Contribution margin per unit**")
        st.markdown(f"## {money(current['contribution'])}")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### Expense Breakdown")
    expense_df = pd.DataFrame(
        {
            "Expense Type": ["Variable/Product Costs", "Fixed Expenses"],
            "Amount (₱)": [current["variable_cost_total"], current["fixed_expenses"]],
        }
    )
    st.bar_chart(expense_df.set_index("Expense Type"), height=200)

    st.info("To change the figures shown here, open **Business Calculator** from the sidebar.")


# ============================================================
# PAGE 2: BUSINESS CALCULATOR
# ============================================================

elif page == "Business Calculator":
    page_header(
        "Business Calculator",
        "Enter your business figures to automatically calculate profitability.",
    )

    input_col, result_col = st.columns([1, 1.15], gap="large")

    with input_col:
        st.markdown("### Business Information")
        st.session_state.business_name = st.text_input(
            "Business name", value=st.session_state.business_name
        )
        st.markdown("#### Product Information")
        st.number_input(
            "Selling price per unit (₱)",
            min_value=0.0,
            step=0.50,
            key="selling_price",
            help="The amount charged to the customer for one unit.",
        )
        st.number_input(
            "Variable cost per unit (₱)",
            min_value=0.0,
            step=0.50,
            key="variable_cost",
            help="The cost that changes with every unit produced or sold.",
        )
        st.markdown("#### Business Expenses and Sales")
        st.number_input(
            "Fixed expenses (₱)",
            min_value=0.0,
            step=100.0,
            key="fixed_expenses",
            help="Expenses that remain fixed within the period being analyzed.",
        )
        st.number_input(
            "Expected sales (units)",
            min_value=0,
            step=1,
            key="expected_quantity",
        )

    # Recalculate after widgets update session state.
    current = calculate_business(
        st.session_state.selling_price,
        st.session_state.variable_cost,
        st.session_state.fixed_expenses,
        st.session_state.expected_quantity,
    )

    with result_col:
        st.markdown("### Automatic Results")
        st.markdown(
            f"""
            <div class="blue-panel">
                <p style="opacity:.9;margin-bottom:4px;">TOTAL REVENUE</p>
                <h2 style="font-size:2.1rem;margin-top:0;">{money(current['revenue'])}</h2>
                <hr style="border-color:rgba(255,255,255,.35);">
                <p>Total Variable Costs <b style="float:right;">{money(current['variable_cost_total'])}</b></p>
                <p>Fixed Expenses <b style="float:right;">{money(current['fixed_expenses'])}</b></p>
                <p>Total Expenses <b style="float:right;">{money(current['total_expenses'])}</b></p>
                <hr style="border-color:rgba(255,255,255,.35);">
                <p style="font-size:1.05rem;">NET PROFIT / LOSS</p>
                <h2 style="margin-top:0;">{money(current['profit'])}</h2>
                <p>Profit Margin <b style="float:right;">{current['margin']:.2f}%</b></p>
                <p>Contribution Margin / Unit <b style="float:right;">{money(current['contribution'])}</b></p>
                <p>Break-even Quantity <b style="float:right;">{(f"{current['break_even']:,} units" if current['break_even'] is not None else "Not achievable")}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        status_message(current)

    st.caption("All calculations update when an input value changes.")


# ============================================================
# PAGE 3: WHAT-IF ANALYSIS
# ============================================================

elif page == "What-if Analysis":
    page_header(
        "What-if Analysis",
        "Experiment with different decisions and compare their effect on projected profit.",
    )

    st.caption(
        "Change the current or proposed selling price, unit cost, and expected sales. "
        "Both setups use the fixed expenses entered in the Business Calculator."
    )

    # Three-column arrangement follows the supplied What-if Analysis mockup:
    # current setup | new setup | calculated results and insights.
    current_col, new_col, results_col = st.columns(
        [1.05, 1.05, 1.35], gap="medium"
    )

    with current_col:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("### Current Set-up")
        st.number_input(
            "Selling price (₱)",
            min_value=0.0,
            step=0.50,
            key="selling_price",
            help="Current amount charged for one unit.",
        )
        st.number_input(
            "Cost per unit (₱)",
            min_value=0.0,
            step=0.50,
            key="variable_cost",
            help="Current cost to produce or provide one unit.",
        )
        st.number_input(
            "Expected sales (units)",
            min_value=0,
            step=1,
            key="expected_quantity",
            help="Current expected number of units to sell.",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with new_col:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("### New Set-up")
        st.number_input(
            "New selling price (₱)",
            min_value=0.0,
            step=0.50,
            key="scenario_price",
            help="Proposed amount charged for one unit.",
        )
        st.number_input(
            "New cost per unit (₱)",
            min_value=0.0,
            step=0.50,
            key="scenario_cost",
            help="Proposed cost to produce or provide one unit.",
        )
        st.number_input(
            "Expected sales (units)",
            min_value=0,
            step=1,
            key="scenario_quantity",
            help="Expected number of units under the proposed setup.",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # Shared fixed expenses are taken from the Business Calculator.
    current = calculate_business(
        st.session_state.selling_price,
        st.session_state.variable_cost,
        st.session_state.fixed_expenses,
        st.session_state.expected_quantity,
    )
    scenario = calculate_business(
        st.session_state.scenario_price,
        st.session_state.scenario_cost,
        st.session_state.fixed_expenses,
        st.session_state.scenario_quantity,
    )
    difference = scenario["profit"] - current["profit"]

    with results_col:
        profit_left, profit_right = st.columns(2)
        with profit_left:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">Current Set-up<br>Projected profit</div>
                    <div class="metric-value">{money(current['profit'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with profit_right:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">New Set-up<br>Projected profit</div>
                    <div class="metric-value">{money(scenario['profit'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        difference_label = (
            "The proposed setup improves projected profit."
            if difference > 0
            else "The proposed setup decreases projected profit."
            if difference < 0
            else "Both setups have the same projected profit."
        )
        difference_prefix = "+" if difference > 0 else ""
        st.markdown(
            f"""
            <div style="background:#dceaff;border:1px solid #c9ddff;
                        padding:16px;border-radius:14px;margin-top:10px;">
                <div style="font-weight:700;color:#173b70;">Profit difference</div>
                <div style="font-size:1.8rem;font-weight:800;color:#0758d5;">
                    {difference_prefix}{money(difference)}
                </div>
                <div style="color:#344054;">{difference_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if difference > 0:
            insight = (
                f"Based on your entered inputs, the proposed setup produces "
                f"{money(difference)} more profit than the current setup."
            )
        elif difference < 0:
            insight = (
                f"Based on your entered inputs, the proposed setup produces "
                f"{money(abs(difference))} less profit than the current setup."
            )
        else:
            insight = "Both setups produce the same projected profit."

        st.markdown(
            f"""
            <div style="background:#484848;color:white;padding:17px;
                        border-radius:14px;margin-top:10px;">
                <div style="font-size:1.05rem;font-weight:750;color:white;">
                    💡 Analysis Insight
                </div>
                <p style="color:white;margin:8px 0 6px 0;">{insight}</p>
                <small style="color:#eeeeee;">
                    Actual profit may vary depending on customer demand and actual sales.
                </small>
            </div>
            """,
            unsafe_allow_html=True,
        )

        be_left, be_right = st.columns(2)
        with be_left:
            current_be_text = (
                "N/A" if current["break_even"] is None
                else f"{current['break_even']:,}"
            )
            st.markdown(
                f"""
                <div class="metric-card" style="margin-top:10px;">
                    <div class="metric-label">Current Break-Even</div>
                    <div class="metric-value">{current_be_text}</div>
                    <div class="metric-note">Units</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with be_right:
            scenario_be_text = (
                "N/A" if scenario["break_even"] is None
                else f"{scenario['break_even']:,}"
            )
            st.markdown(
                f"""
                <div class="metric-card" style="margin-top:10px;">
                    <div class="metric-label">New Break-Even</div>
                    <div class="metric-value">{scenario_be_text}</div>
                    <div class="metric-note">Units</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("### Profit Comparison")
    comparison_df = pd.DataFrame(
        {"Projected Profit / Loss (₱)": [current["profit"], scenario["profit"]]},
        index=["Current", "Proposed"],
    )
    st.bar_chart(comparison_df, height=260)

    if current["contribution"] <= 0:
        st.warning(
            "The current setup's selling price is equal to or lower than its "
            "variable cost. It cannot generate a positive contribution per unit."
        )
    if scenario["contribution"] <= 0:
        st.warning(
            "The new setup's selling price is equal to or lower than its "
            "variable cost. It cannot generate a positive contribution per unit."
        )

    st.caption(
        f"Shared fixed expenses used for both setups: {money(st.session_state.fixed_expenses)}. "
        "Change this amount in the Business Calculator. Results are mathematical "
        "comparisons based on user-provided assumptions, not guaranteed outcomes."
    )


# ============================================================
# PAGE 4: TARGET PROFIT PLANNER
# ============================================================

elif page == "Target Profit Planner":
    page_header(
        "Target Profit Planner",
        "Find out how many units you need to sell to reach your desired profit.",
    )

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown("### Set Your Profit Goal")
        st.number_input(
            "Desired net profit (₱)",
            min_value=0.0,
            step=500.0,
            key="target_profit",
        )
        st.markdown("#### Based on your current calculator inputs")
        st.write(f"Selling price: **{money(st.session_state.selling_price)}**")
        st.write(f"Variable cost per unit: **{money(st.session_state.variable_cost)}**")
        st.write(f"Fixed expenses: **{money(st.session_state.fixed_expenses)}**")
        st.write(f"Current expected sales: **{st.session_state.expected_quantity:,} units**")

    target_units = calculate_target_sales(
        st.session_state.selling_price,
        st.session_state.variable_cost,
        st.session_state.fixed_expenses,
        st.session_state.target_profit,
    )

    with right:
        st.markdown("### Your Target Results")
        if target_units is None:
            st.error(
                "The target cannot be reached with the current selling price and variable cost. "
                "The selling price must be greater than the variable cost per unit."
            )
        else:
            required_revenue = target_units * st.session_state.selling_price
            additional = max(0, target_units - st.session_state.expected_quantity)
            st.markdown(
                f"""
                <div class="blue-panel">
                    <p style="margin-bottom:4px;">REQUIRED SALES QUANTITY</p>
                    <h2 style="font-size:2.5rem;margin-top:0;">{target_units:,} units</h2>
                    <hr style="border-color:rgba(255,255,255,.35);">
                    <p>Required Revenue <b style="float:right;">{money(required_revenue)}</b></p>
                    <p>Current Expected Units <b style="float:right;">{st.session_state.expected_quantity:,}</b></p>
                    <p>Additional Units Needed <b style="float:right;">{additional:,}</b></p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            if additional == 0:
                st.success("Your current expected sales quantity is sufficient to reach this target.")
            else:
                st.info(f"You need to sell {additional:,} additional units beyond your current estimate.")

    st.caption("Required sales quantity is rounded up to the next whole unit so the target profit is met or exceeded.")


# ============================================================
# PAGE 5: BUSINESS SUMMARY
# ============================================================

elif page == "Business Summary":
    page_header(
        "Business Summary",
        "A consolidated overview of your current calculations and planning results.",
    )

    current = calculate_business(
        st.session_state.selling_price,
        st.session_state.variable_cost,
        st.session_state.fixed_expenses,
        st.session_state.expected_quantity,
    )
    scenario = calculate_business(
        st.session_state.scenario_price,
        st.session_state.scenario_cost,
        st.session_state.fixed_expenses,
        st.session_state.scenario_quantity,
    )
    target_units = calculate_target_sales(
        st.session_state.selling_price,
        st.session_state.variable_cost,
        st.session_state.fixed_expenses,
        st.session_state.target_profit,
    )

    st.markdown(f"**Business:** {st.session_state.business_name}")
    st.markdown(f"**Report date:** {date.today().strftime('%B %d, %Y')}")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### Calculator Summary")
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.write(f"Selling Price: **{money(st.session_state.selling_price)}**")
        st.write(f"Unit Cost: **{money(st.session_state.variable_cost)}**")
        st.write(f"Fixed Expenses: **{money(st.session_state.fixed_expenses)}**")
        st.write(f"Expected Sales: **{st.session_state.expected_quantity:,} units**")
        st.divider()
        st.markdown(f"**Projected Net Profit: {money(current['profit'])}**")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown("### What-if Summary")
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.write(f"Current Setup Profit: **{money(current['profit'])}**")
        st.write(f"Proposed Setup Profit: **{money(scenario['profit'])}**")
        st.write(f"Profit Difference: **{money(scenario['profit'] - current['profit'])}**")
        st.write(f"Proposed Break-even: **{'Not achievable' if scenario['break_even'] is None else str(scenario['break_even']) + ' units'}**")
        st.markdown("</div>", unsafe_allow_html=True)

    with c3:
        st.markdown("### Target Profit Summary")
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.write(f"Desired Net Profit: **{money(st.session_state.target_profit)}**")
        st.write(f"Required Sales: **{'Not achievable' if target_units is None else f'{target_units:,} units'}**")
        if target_units is None:
            st.write("Additional Units Needed: **Not available**")
        else:
            st.write(f"Additional Units Needed: **{max(0, target_units - st.session_state.expected_quantity):,} units**")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### Current Financial Results")
    results_df = pd.DataFrame(
        [
            ["Total Revenue", current["revenue"]],
            ["Total Variable Costs", current["variable_cost_total"]],
            ["Fixed Expenses", current["fixed_expenses"]],
            ["Total Expenses", current["total_expenses"]],
            ["Net Profit / Loss", current["profit"]],
            ["Profit Margin (%)", current["margin"]],
            ["Contribution Margin per Unit", current["contribution"]],
        ],
        columns=["Financial Measure", "Calculated Value"],
    )
    results_df["Calculated Value"] = [
        money(current["revenue"]),
        money(current["variable_cost_total"]),
        money(current["fixed_expenses"]),
        money(current["total_expenses"]),
        money(current["profit"]),
        f"{current['margin']:.2f}%",
        money(current["contribution"]),
    ]
    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True,
    )

    report = make_report(current, scenario, st.session_state.target_profit, target_units)
    st.download_button(
        "⬇ Download Business Summary Report",
        data=report,
        file_name="business_profitability_summary.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.caption(
        "This system provides basic financial analysis based on user-entered information. "
        "It does not replace accounting records or professional financial advice."
    )


# --------------------------- FOOTER ---------------------------

st.markdown("---")
st.caption(
    "Small Business Profitability and Break-Even Analysis System Using Python | "
    "Academic project prototype | Results depend on user-provided inputs."
)
