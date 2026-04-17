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
    suggestions = []
    
    # 1. Performance/Score Based
    if score < 40:
        suggestions.append(f"Your overall score is critical ({score:.1f}%); this stems from multiple gaps in your current routine; you need an immediate intervention with a structured 30-day recovery plan.")
    elif score < 70:
        suggestions.append(f"You are in the mid-tier range; while you have a foundation, your consistency is fluctuating; focus on bridging the gap between 'knowing' and 'performing' through active recall.")
    else:
        suggestions.append(f"Excellent performance level reached; your current methods are highly effective; consider moving toward teaching peers or tackling advanced 'out-of-syllabus' concepts to further sharpen your edge.")

    # 2. Attendance Based
    if attendance < 75:
        suggestions.append(f"Regular classroom attendance is below the institutional threshold ({attendance}%); missing live lectures leads to fragmented understanding of complex topics; prioritize attending the next 10 consecutive sessions to rebuild momentum.")
    else:
        suggestions.append(f"Your strong attendance record ({attendance}%) is your biggest asset; being present helps you absorb subtle nuances in {subject} and other subjects; maintain this to ensure no conceptual gaps occur.")

    # 3. Marks/Academic Based
    if marks_percent < 60:
        val = 60 - marks_percent
        suggestions.append(f"Your current subject mastery in {subject} shows a {val:.1f}% deficit from the target; this indicates a potential struggle with core fundamentals; allocate the first hour of every study session specifically for 'Back-to-Basics' revision.")
    else:
        suggestions.append(f"You have a solid grasp of {subject} topics ({marks_percent}%); you're likely performing above the class average; start practicing previous years' advanced papers to maintain this competitive advantage.")

    # 4. Study Hours Based
    if study_hours < 4:
        suggestions.append(f"Daily deep-work duration is currently low ({study_hours} hrs); short sessions often lack the depth needed for long-term retention; try the Pomodoro technique to gradually scale up to at least 5 focused hours.")
    elif study_hours > 10:
        suggestions.append(f"Your study intensity is extremely high ({study_hours} hrs); while dedicated, this risks cognitive burnout and diminishing returns; ensure you include 15-minute 'active breaks' every 90 minutes to keep your mind fresh.")
    else:
        suggestions.append(f"Your study schedule ({study_hours} hrs) is well-balanced for the current academic load; this consistency prevents last-minute cramming; keep this steady pace to avoid exam-week stress.")

    # 5. Dynamic/Reasoning Based (Randomized Variations)
    extra_tips = [
        "Your data suggests you might be a visual learner; try converting complex notes into mind maps to speed up revision.",
        "Peer-to-peer discussion could be the missing link; try explaining a difficult concept to a friend to test your true understanding.",
        f"The relationship between your study hours and score indicates high efficiency; you're getting more done in less time than average.",
        "Mental well-being is a core part of academic success; ensure you are getting at least 7 hours of sleep to consolidate what you learn."
    ]
    
    # Ensure variety and at least 5 suggestions
    while len(suggestions) < 5:
        tip = random.choice(extra_tips)
        if tip not in suggestions:
            suggestions.append(tip)
            
    return suggestions[:6] # Return 5-6 suggestions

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
        
    # Weak Subjects (Dynamic reasoning)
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