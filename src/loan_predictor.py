import os
import joblib
import pandas as pd


MODEL_PATH = os.path.join("models", "loan_model.pkl")
SCALER_PATH = os.path.join("models", "scaler.pkl")


def predict_loan_eligibility(
    gender: str,
    married: str,
    dependents: int,
    education: str,
    self_employed: str,
    monthly_income: float,
    coapplicant_income: float,
    loan_amount: float,
    loan_term_months: int,
    credit_history: int,
    property_area: str,
) -> dict:
    """Predicts loan approval status and probability using the trained ML model."""
    if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
        return {
            "error": "Model files not found. Please run notebooks/EDA_and_Model_Training.ipynb first."
        }

    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    total_income = monthly_income + coapplicant_income
    loan_to_income_ratio = loan_amount / (total_income + 1)

    input_df = pd.DataFrame(
        [
            {
                "Gender": 1 if gender == "Male" else 0,
                "Married": 1 if married == "Yes" else 0,
                "Dependents": dependents,
                "Education": 1 if education == "Graduate" else 0,
                "Self_Employed": 1 if self_employed == "Yes" else 0,
                "Loan_Amount_Term": loan_term_months,
                "Credit_History": credit_history,
                "Property_Area": {"Rural": 0, "Semiurban": 1, "Urban": 2}[property_area],
                "Loan_to_Income_Ratio": loan_to_income_ratio,
            }
        ]
    )

    scaled_input = scaler.transform(input_df)
    prediction = model.predict(scaled_input)[0]
    probability = model.predict_proba(scaled_input)[0][1] * 100

    return {
        "approved": bool(prediction == 1),
        "probability": round(probability, 2),
        "loan_to_income_ratio": round(loan_to_income_ratio, 2),
    }