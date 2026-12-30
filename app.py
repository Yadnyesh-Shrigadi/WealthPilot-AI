import streamlit as st
from src.financial_engine import (
    calculate_lump_sum,
    calculate_sip,
    compare_cash_vs_loan,
    get_loan_recommendations,
    get_investment_tips,
)
from src.loan_predictor import predict_loan_eligibility

st.set_page_config(
    page_title="WealthPilot AI | Investment & Loan Guidance",
    page_icon="📈",
    layout="wide",
)

st.title("📈 WealthPilot AI: Investment Strategy & Loan Optimizer")
st.caption("Developed by Yadnyesh Yogesh Shrigadi | AI/ML Financial Decision Support Prototype")

# Quick-start guide for first-time users
with st.expander("ℹ️ How to use WealthPilot AI (Start Here)", expanded=True):
    st.markdown(
        """
        1. **Set Your Profile (Left Sidebar):** Enter your age, monthly salary, and risk preference.
        2. **Choose a Tab Below:** Plan Lump Sum/SIP investments, compare **Pay Cash vs. Invest & Borrow**, or check **AI Loan Eligibility**.
        3. **Adjust Numbers Anytime:** All charts and recommendations update automatically as you type.
        """
    )

# Sidebar Profile (Starts at 0 / minimum)
st.sidebar.header("👤 Step 1: Your Financial Profile")
age = st.sidebar.slider("Age", 18, 65, 20)
monthly_salary = st.sidebar.number_input(
    "Monthly Salary (₹)",
    min_value=0,
    value=0,
    step=5000,
    help="Enter your monthly take-home income in rupees.",
)
risk_profile = st.sidebar.selectbox(
    "Risk Tolerance",
    ["Conservative (Low Risk)", "Moderate (Balanced)", "Aggressive (High Growth)"],
    index=1,
)
has_emergency_fund = st.sidebar.checkbox("I already have a 6-month Emergency Fund", value=False)

tab1, tab2, tab3 = st.tabs(
    [
        "💰 Investment Planner (Lump Sum & SIP)",
        "⚖️ Pay Cash vs. Invest & Take Loan",
        "🏦 Loan Eligibility AI & Loan Guide",
    ]
)

# ---------------- TAB 1: INVESTMENT PLANNER ----------------
with tab1:
    st.subheader("Lump Sum vs. Monthly Salary SIP Projection")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        lump_sum_amt = st.number_input(
            "One-Time Lump Sum (₹)",
            min_value=0,
            value=0,
            step=10000,
            help="Cash you want to invest all at once today.",
        )
    with col2:
        monthly_sip_amt = st.number_input(
            "Monthly Salary SIP (₹)",
            min_value=0,
            value=0,
            step=1000,
            help="Amount you can invest every month from your salary.",
        )
    with col3:
        expected_return = st.slider("Expected Annual Return (%)", 4.0, 20.0, 12.0, 0.5)
    with col4:
        inv_years = st.slider("Investment Horizon (Years)", 1, 30, 5)

    if lump_sum_amt == 0 and monthly_sip_amt == 0:
        st.info("👆 Enter a **One-Time Lump Sum** or **Monthly Salary SIP** amount above to see your wealth projection chart.")
    else:
        ls_res = calculate_lump_sum(lump_sum_amt, expected_return, inv_years)
        sip_res = calculate_sip(monthly_sip_amt, expected_return, inv_years)

        m1, m2, m3 = st.columns(3)
        m1.metric("Lump Sum Future Value", f"₹{ls_res['future_value']:,.0f}", f"+₹{ls_res['profit']:,.0f} profit")
        m2.metric("Monthly SIP Future Value", f"₹{sip_res['future_value']:,.0f}", f"+₹{sip_res['profit']:,.0f} profit")
        combined_total = ls_res["future_value"] + sip_res["future_value"]
        m3.metric("Combined Hybrid Wealth", f"₹{combined_total:,.0f}")

        growth_df = ls_res["yearly_df"].merge(sip_res["yearly_df"], on="Year").set_index("Year")
        st.line_chart(growth_df)

    st.markdown("### 💡 Personalized Investing Tips")
    for tip in get_investment_tips(age, risk_profile, has_emergency_fund):
        st.info(tip)

# ---------------- TAB 2: CASH VS LOAN OPTIMIZER ----------------
with tab2:
    st.subheader("Should You Pay Full Cash or Invest Cash & Take a Loan?")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        purchase_amount = st.number_input(
            "Purchase / Capital Amount (₹)",
            min_value=0,
            value=0,
            step=25000,
            help="Total cost of the item or capital you have available.",
        )
    with c2:
        loan_rate = st.slider("Loan Interest Rate (%)", 6.0, 20.0, 9.0, 0.25)
    with c3:
        invest_rate = st.slider("Expected Investment Return (%)", 6.0, 20.0, 12.0, 0.5)
    with c4:
        loan_years = st.slider("Loan Tenure (Years)", 1, 20, 5)

    if purchase_amount == 0 or monthly_salary == 0:
        st.info("👈 Enter your **Monthly Salary** in the left sidebar and a **Purchase / Capital Amount** above to run the Cash vs. Loan comparison.")
    else:
        comp = compare_cash_vs_loan(purchase_amount, invest_rate, loan_rate, loan_years, monthly_salary)

        if "Invest Full Cash" in comp["verdict"]:
            st.success(f"**AI Recommendation: {comp['verdict']}** — {comp['reason']}")
        else:
            st.warning(f"**AI Recommendation: {comp['verdict']}** — {comp['reason']}")

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Monthly Loan EMI", f"₹{comp['emi']:,.0f}", f"{comp['dti_ratio']}% of Salary")
        k2.metric("Total Loan Interest", f"₹{comp['total_interest']:,.0f}")
        k3.metric("Path 1: Pay Cash + SIP", f"₹{comp['path1_wealth']:,.0f}")
        k4.metric("Path 2: Invest + Loan", f"₹{comp['path2_wealth']:,.0f}")

        st.line_chart(comp["chart_df"].set_index("Year"))

# ---------------- TAB 3: ML LOAN ELIGIBILITY & LOAN GUIDE ----------------
with tab3:
    st.subheader("AI Loan Approval Predictor (Trained ML Model)")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        gender = st.selectbox("Gender", ["Male", "Female"])
        married = st.selectbox("Married", ["No", "Yes"])
        dependents = st.selectbox("Dependents", [0, 1, 2, 3])
    with col_b:
        education = st.selectbox("Education", ["Graduate", "Not Graduate"])
        self_employed = st.selectbox("Self Employed", ["No", "Yes"])
        property_area = st.selectbox("Property Area", ["Urban", "Semiurban", "Rural"])
    with col_c:
        coapp_income = st.number_input("Co-applicant Monthly Income (₹)", min_value=0, value=0, step=5000)
        req_loan_amt = st.number_input(
            "Requested Loan Amount (₹)",
            min_value=0,
            value=0,
            step=25000,
            help="Total loan amount you want to apply for.",
        )
        loan_term_options = {
            "6 Months": 6,
            "1 Year (12 Months)": 12,
            "1.5 Years (18 Months)": 18,
            "2 Years (24 Months)": 24,
            "3 Years (36 Months)": 36,
            "4 Years (48 Months)": 48,
            "5 Years (60 Months)": 60,
            "7 Years (84 Months)": 84,
            "10 Years (120 Months)": 120,
            "12 Years (144 Months)": 144,
            "15 Years (180 Months)": 180,
            "20 Years (240 Months)": 240,
        }
        selected_term_label = st.selectbox("Loan Term", list(loan_term_options.keys()), index=0)
        loan_term = loan_term_options[selected_term_label]
        credit_history = st.selectbox(
            "Credit History",
            [1, 0],
            format_func=lambda x: "Good (1)" if x == 1 else "Poor / Defaults (0)",
        )

    if st.button("Predict Loan Approval", type="primary"):
        if (monthly_salary + coapp_income) == 0:
            st.warning("👈 Please enter your **Monthly Salary** in the sidebar (or Co-applicant Income) before predicting.")
        elif req_loan_amt == 0:
            st.warning("👆 Please enter a **Requested Loan Amount** greater than ₹0.")
        else:
            result = predict_loan_eligibility(
                gender, married, dependents, education, self_employed,
                monthly_salary, coapp_income, req_loan_amt, loan_term,
                credit_history, property_area
            )
            if "error" in result:
                st.error(result["error"])
            else:
                if result["approved"]:
                    st.success(f"✅ High Approval Likelihood ({result['probability']}%)")
                else:
                    st.error(f"❌ Low Approval Likelihood ({result['probability']}%)")
                st.caption(f"Calculated Loan-to-Monthly-Income Ratio: {result['loan_to_income_ratio']}x")

    st.markdown("---")
    st.subheader("📊 Which Loan Type is Best?")
    st.dataframe(get_loan_recommendations("General"), hide_index=True, use_container_width=True)