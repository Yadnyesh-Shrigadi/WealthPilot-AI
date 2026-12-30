# WealthPilot AI: Intelligent Investment Strategy & Loan Optimization System

**Author:** Yadnyesh Yogesh Shrigadi  

## Overview
WealthPilot AI is an AI/ML-powered financial decision-support prototype built in Python. It helps individuals compare **Lump Sum vs. Monthly SIP** investing, evaluate whether to **pay cash or invest full cash while taking a loan**, compare loan types, and predict **loan approval probability** using a trained Scikit-learn model.

## Key Features
- **Investment Planner:** Projects Lump Sum, Monthly SIP, and combined hybrid returns with tailored investing tips.
- **Pay Cash vs. Invest & Borrow Optimizer:** Compares net wealth across both paths while checking Debt-to-Income (DTI) safety limits.
- **ML Loan Eligibility Predictor:** Trained on the Kaggle Loan Prediction dataset (comparing Logistic Regression and Random Forest).
- **Loan Comparison Guide:** Evaluates Home Loans, Loan Against Mutual Funds (LAMF), Auto Loans, and Personal Loans.

## Tech Stack
- **Language:** Python
- **Data & ML:** Pandas, NumPy, Scikit-learn, Joblib
- **Visualization:** Matplotlib, Seaborn
- **Web Prototype:** Streamlit

## How to Run Locally
```bash
pip install -r requirements.txt
# 1. Run notebooks/EDA_and_Model_Training.ipynb to generate models/loan_model.pkl
# 2. Launch the web app:
streamlit run app.py