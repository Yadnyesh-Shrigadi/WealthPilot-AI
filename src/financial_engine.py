import pandas as pd


def calculate_lump_sum(principal: float, annual_rate: float, years: int) -> dict:
    """Calculates compound growth for a one-time lump sum investment."""
    r = annual_rate / 100.0
    future_value = principal * ((1 + r) ** years)
    profit = future_value - principal

    yearly_data = [
        {"Year": y, "Lump Sum Value (₹)": round(principal * ((1 + r) ** y), 2)}
        for y in range(years + 1)
    ]
    return {
        "invested": round(principal, 2),
        "future_value": round(future_value, 2),
        "profit": round(profit, 2),
        "yearly_df": pd.DataFrame(yearly_data),
    }


def calculate_sip(monthly_amount: float, annual_rate: float, years: int) -> dict:
    """Calculates future value of monthly salary contributions (SIP)."""
    monthly_rate = (annual_rate / 100.0) / 12.0
    months = years * 12

    if monthly_rate == 0:
        future_value = monthly_amount * months
    else:
        future_value = (
            monthly_amount
            * (((1 + monthly_rate) ** months - 1) / monthly_rate)
            * (1 + monthly_rate)
        )

    total_invested = monthly_amount * months
    profit = future_value - total_invested

    yearly_data = []
    for y in range(years + 1):
        m = y * 12
        if m == 0:
            val = 0.0
        elif monthly_rate == 0:
            val = monthly_amount * m
        else:
            val = (
                monthly_amount
                * (((1 + monthly_rate) ** m - 1) / monthly_rate)
                * (1 + monthly_rate)
            )
        yearly_data.append({"Year": y, "Monthly SIP Value (₹)": round(val, 2)})

    return {
        "invested": round(total_invested, 2),
        "future_value": round(future_value, 2),
        "profit": round(profit, 2),
        "yearly_df": pd.DataFrame(yearly_data),
    }


def calculate_emi(loan_amount: float, annual_interest_rate: float, years: int) -> dict:
    """Calculates monthly EMI, total payment, and total interest."""
    monthly_rate = (annual_interest_rate / 100.0) / 12.0
    months = years * 12

    if monthly_rate == 0:
        emi = loan_amount / months
    else:
        emi = (
            loan_amount
            * monthly_rate
            * ((1 + monthly_rate) ** months)
            / (((1 + monthly_rate) ** months) - 1)
        )

    total_payment = emi * months
    total_interest = total_payment - loan_amount

    return {
        "emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2),
    }


def compare_cash_vs_loan(
    amount: float,
    inv_return_rate: float,
    loan_interest_rate: float,
    years: int,
    monthly_salary: float,
) -> dict:
    """
    Compares:
      Path 1 (Pay Cash): Spend cash upfront, then invest the saved EMI every month via SIP.
      Path 2 (Invest Cash & Take Loan): Invest full cash as lump sum and pay monthly loan EMI.
    """
    emi_info = calculate_emi(amount, loan_interest_rate, years)
    emi = emi_info["emi"]

    # Path 1: Pay cash today, invest the equivalent EMI monthly
    path1_sip = calculate_sip(emi, inv_return_rate, years)
    path1_final_wealth = path1_sip["future_value"]

    # Path 2: Invest full cash upfront as lump sum, pay EMI from salary
    path2_lump = calculate_lump_sum(amount, inv_return_rate, years)
    path2_final_wealth = path2_lump["future_value"]

    # Debt-to-Income check
    dti_ratio = (emi / monthly_salary) * 100 if monthly_salary > 0 else 100.0

    # Yearly comparison DataFrame for plotting
    chart_df = pd.DataFrame(
        {
            "Year": path1_sip["yearly_df"]["Year"],
            "Path 1: Pay Cash + Invest Saved EMI (₹)": path1_sip["yearly_df"]["Monthly SIP Value (₹)"],
            "Path 2: Invest Full Cash + Take Loan (₹)": path2_lump["yearly_df"]["Lump Sum Value (₹)"],
        }
    )

    wealth_diff = round(path2_final_wealth - path1_final_wealth, 2)

    if dti_ratio > 40:
        verdict = "Pay Cash (High EMI Risk)"
        reason = (
            f"The monthly EMI (₹{emi:,.0f}) takes up {dti_ratio:.1f}% of your salary, "
            "which exceeds the safe 40% Debt-to-Income limit. Avoid taking this loan."
        )
    elif path2_final_wealth > path1_final_wealth:
        verdict = "Invest Full Cash & Take Loan"
        reason = (
            f"Your expected investment return ({inv_return_rate}%) beats the loan rate "
            f"({loan_interest_rate}%), and your EMI is manageable ({dti_ratio:.1f}% of salary). "
            f"Leveraging the loan leaves you ahead by ₹{abs(wealth_diff):,.0f}."
        )
    else:
        verdict = "Pay Full Cash"
        reason = (
            f"The loan interest ({loan_interest_rate}%) is too high compared to your expected "
            f"return ({inv_return_rate}%). Paying cash and investing the saved EMI leaves you "
            f"ahead by ₹{abs(wealth_diff):,.0f}."
        )

    return {
        "emi": emi,
        "total_interest": emi_info["total_interest"],
        "dti_ratio": round(dti_ratio, 2),
        "path1_wealth": path1_final_wealth,
        "path2_wealth": path2_final_wealth,
        "wealth_difference": wealth_diff,
        "verdict": verdict,
        "reason": reason,
        "chart_df": chart_df,
    }


def get_loan_recommendations(purpose: str) -> pd.DataFrame:
    """Returns a comparison table of loan types and highlights the best fit."""
    loans = [
        {
            "Loan Type": "Home Loan",
            "Typical Interest (%)": "8.3% – 9.5%",
            "Collateral": "Property",
            "Best For": "House purchase, long-term wealth leverage, tax benefits",
            "Arbitrage Friendly?": "Yes (Lowest Rate)",
        },
        {
            "Loan Type": "Loan Against Mutual Funds / Securities (LAMF)",
            "Typical Interest (%)": "9.5% – 11.0%",
            "Collateral": "Mutual Funds / Shares",
            "Best For": "Short-to-medium liquidity without selling growing investments",
            "Arbitrage Friendly?": "Moderate",
        },
        {
            "Loan Type": "Auto / Vehicle Loan",
            "Typical Interest (%)": "8.8% – 10.5%",
            "Collateral": "Vehicle",
            "Best For": "Buying a car/bike while keeping lump sum invested in equity",
            "Arbitrage Friendly?": "Conditional (Only if inv. > 12%)",
        },
        {
            "Loan Type": "Personal Loan",
            "Typical Interest (%)": "11.5% – 18.0%",
            "Collateral": "None (Unsecured)",
            "Best For": "Emergencies only; avoid for investing or lifestyle purchases",
            "Arbitrage Friendly?": "No (Too Expensive)",
        },
    ]
    df = pd.DataFrame(loans)
    return df


def get_investment_tips(age: int, risk_profile: str, has_emergency_fund: bool) -> list:
    """Generates personalized investment guidance tips."""
    tips = []

    if not has_emergency_fund:
        tips.append(
            "Build an Emergency Fund first: Park 6 months of living expenses in a Liquid Fund or high-yield FD before investing in equities."
        )

    if risk_profile == "Conservative (Low Risk)":
        tips.append(
            "Suggested Allocation: 65% Debt/FD/PPF, 25% Nifty 50 Index Fund, 10% Gold ETF."
        )
    elif risk_profile == "Moderate (Balanced)":
        tips.append(
            "Suggested Allocation: 55% Nifty 50 / Flexi-Cap Mutual Funds, 35% Debt/PPF, 10% Gold."
        )
    else:
        tips.append(
            "Suggested Allocation: 75% Equity (Index + Mid-Cap Funds), 15% Debt, 10% Gold."
        )

    if age < 30:
        tips.append(
            "Time is your biggest advantage: Automate a monthly SIP right after salary credit to benefit from rupee-cost averaging."
        )
    else:
        tips.append(
            "Rebalance annually: Gradually shift profits from high-volatility equity into safer debt instruments as major goals approach."
        )

    tips.append(
        "Never invest borrowed money from a Personal Loan or Credit Card—interest rates (12%–36%) almost always beat safe market returns."
    )
    return tips