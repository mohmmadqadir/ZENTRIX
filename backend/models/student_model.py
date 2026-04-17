import numpy as np
import random
from sklearn.ensemble import RandomForestRegressor

# --- ADVANCED SYNTHETIC DATASET CREATION ---
def generate_student_data(samples=1200):
    np.random.seed(42)
    X = []
    y = []
    for _ in range(samples):
        # Features
        marks_percent = np.random.uniform(10.0, 100.0)
        attendance = np.random.uniform(20.0, 100.0)
        study_hours = np.random.uniform(0.0, 15.0)
        
        # Complex non-linear relationship for "Real AI" feel
        # Base score based on marks (primary)
        base = (marks_percent * 0.55)
        # Attendance impact (diminishing returns)
        att_impact = (np.log1p(attendance) / np.log1p(100)) * 25
        # Study hours impact (significant until 6-8 hours, then flattens)
        study_impact = min(study_hours * 3.5, 20 + (study_hours - 6) * 0.5) if study_hours > 6 else study_hours * 3.5
        
        target = base + att_impact + study_impact
        # Add realistic noise
        target = min(100.0, max(0.0, target + np.random.normal(0, 4)))
        
        X.append([marks_percent, attendance, study_hours])
        y.append(target)
    return np.array(X), np.array(y)

X_train, y_train = generate_student_data()
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

def generate_smart_suggestions(score, marks_percent, attendance, study_hours, subject):
    high_suggestions = [
        "You are performing well, maintain consistency in your study routine.",
        "Keep practicing regularly to retain your strong performance.",
        "Try solving advanced-level questions to further improve your skills.",
        "Your dedication is showing; consider assisting peers to deepen your own understanding.",
        "Excellent grasp of the subject! Start exploring real-world applications of these concepts."
    ]
    
    medium_suggestions = [
        "You are doing moderately well, consistent revision can boost your score.",
        "Focus on weak areas to improve your overall performance.",
        "Allocate more time to difficult topics within the subject.",
        "Try taking mock tests to improve your speed and accuracy.",
        "Stay consistent; you're on the path to high performance."
    ]
    
    low_suggestions = [
        "Your performance is low, focus on strengthening fundamentals.",
        "Increase study time and revise concepts regularly.",
        "Seek guidance for topics where you feel stuck.",
        "Consistency in attendance is key to catching up with the curriculum.",
        "Don't get discouraged; focus on small, daily improvements."
    ]
    
    # Bucket logic for reinforcement suggestions
    if score > 70:
        base_suggestions = high_suggestions
    elif score >= 40:
        base_suggestions = medium_suggestions
    else:
        base_suggestions = low_suggestions

    # Always include exactly 5 suggestions
    final_suggestions = random.sample(base_suggestions, 5)
            
    return final_suggestions

def predict_student(marks, max_marks, attendance, study_hours, subject=""):
    marks_percent = (marks / max_marks * 100) if max_marks > 0 else 0
    
    # ML Prediction
    input_data = np.array([[marks_percent, attendance, study_hours]])
    prediction = float(rf_model.predict(input_data)[0])
    prediction = min(100.0, max(0.0, prediction))
    
    # Risk Logic (Requested: <40 High, 40-70 Medium, >70 Low)
    if prediction < 40:
        risk = "High"
    elif prediction <= 70:
        risk = "Medium"
    else:
        risk = "Low"
    
    # Preserve weak_subjects for current UI support
    weak_subjects = []
    if marks_percent < 60:
        weak_subjects.append(subject if subject else "General Academics")
        
    suggestions = generate_smart_suggestions(prediction, marks_percent, attendance, study_hours, subject or "this subject")
        
    return {
        "prediction": round(prediction, 1),
        "risk": risk,
        "weak_subjects": weak_subjects,
        "suggestions": suggestions
    }