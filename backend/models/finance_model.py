import numpy as np
import random
from sklearn.ensemble import RandomForestRegressor

# --- FINANCE DATASET CREATION ---
def generate_finance_data(samples=600):
    np.random.seed(42)
    X = []
    y = []
    for _ in range(samples):
        income = np.random.uniform(1000, 20000)
        # Expenses fluctuate, high risk of overspending in lower income brackets
        expenses = np.random.uniform(500, income * 1.2) 
        
        savings = income - expenses
        savings_ratio = savings / income if income > 0 else -1
        
        # Calculate a "Health Score" for the target
        # Income vs Expense balance (50%)
        balance_score = 50 + (savings_ratio * 50)
        # Baseline stability (potential for growth)
        stability = min(25, (income / 5000) * 5)
        
        score = balance_score + stability
        score = min(100.0, max(0.0, score + np.random.normal(0, 3)))
        
        X.append([income, expenses, savings, savings_ratio])
        y.append(score)
    return np.array(X), np.array(y)

X_train, y_train = generate_finance_data()
rf_finance = RandomForestRegressor(n_estimators=50, random_state=42)
rf_finance.fit(X_train, y_train)

def generate_finance_suggestions(score, income, expenses, savings, savings_ratio):
    suggestions = []
    
    if income <= 0:
        return ["Your income data is missing or zero. AI cannot analyze your health without a revenue stream.", "Prioritize identifying your primary income source before budgeting."]

    if savings_ratio < 0:
        suggestions.append(f"CRITICAL: Your overspending is at {abs(savings_ratio)*100:.1f}%; your current lifestyle is being funded by debt or savings depletion; you must cut all non-essential 'Want' category spending immediately.")
    elif savings_ratio < 0.2:
        suggestions.append(f"Your savings rate is below the 20% healthy benchmark ({savings_ratio*100:.1f}%); even a minor emergency could disrupt your financial stability; consider the 'Envelope Method' for tighter expense control.")
    else:
        suggestions.append(f"Impressive savings rate of {savings_ratio*100:.1f}%; you are currently building a robust safety net; ensure this surplus is staying in a high-yield account or diversified investments.")

    if expenses > (income * 0.5):
        suggestions.append("Fixed and variable costs are consuming more than 50% of your revenue; this limits your ability to scale your net worth; look for recurring subscriptions that you no longer utilize.")
    
    # ML Score based advice
    if score > 80:
        suggestions.append("Your financial health is in the top bracket; you are ready for more aggressive wealth-building strategies; consider diversifying into index funds or real estate if liquidity allows.")
    elif score > 50:
        suggestions.append("You have moderate financial stability; you have the basics covered but lack a significant growth engine; try to automate your savings to remove the 'temptation' from decision making.")
    else:
        suggestions.append("Financial health is currently low; this is often a result of 'Lifestyle Creep'—where spending rises alongside income; perform a line-item audit of your bank statement from the last 30 days.")

    extra_tips = [
        "Create an 'Emergency Fund' consisting of 6 months of expenses to handle unpredictable events.",
        "Consider using the 50/30/20 rule: 50% for Needs, 30% for Wants, and 20% for Savings.",
        "Your data shows potential for higher savings if you optimize your 'Other' category expenses.",
        "Financial literacy is an investment; take 30 minutes each week to read about tax-saving instruments."
    ]
    
    while len(suggestions) < 5:
        tip = random.choice(extra_tips)
        if tip not in suggestions:
            suggestions.append(tip)
            
    return suggestions[:6]

def analyze_finance(income, expenses_dict):
    total_expense = sum(expenses_dict.values())
    savings = income - total_expense
    savings_ratio = savings / income if income > 0 else 0
    
    # ML Prediction
    input_data = np.array([[income, total_expense, savings, savings_ratio]])
    health_score = float(rf_finance.predict(input_data)[0])
    health_score = min(100.0, max(0.0, health_score))
    
    # Determine Risk (Mapping score back to categorical for UI)
    if health_score > 75:
        risk = "Low"
    elif health_score > 40:
        risk = "Medium"
    else:
        risk = "High"

    suggestions = generate_finance_suggestions(health_score, income, total_expense, savings, savings_ratio)
    
    return {
        "income": float(income),
        "total_expense": float(total_expense),
        "savings": round(float(savings), 2),
        "savings_rate": round(float(savings_ratio * 100), 1),
        "prediction": round(health_score, 1),
        "risk": risk,
        "suggestions": suggestions
    }