import numpy as np
import random
from sklearn.ensemble import RandomForestClassifier

SYMPTOMS_LIST = [
    'Fever', 'Cough', 'Headache', 'Fatigue', 'Sore Throat',
    'Runny Nose', 'Body Ache', 'Nausea', 'Dizziness', 'Chest Pain',
    'Shortness of Breath', 'Sneezing', 'Chills', 'Vomiting', 'Diarrhea',
    'Loss of Appetite', 'Joint Pain', 'Rash', 'Blurred Vision', 'Frequent Urination'
]

# --- DISEASE DATASET ---
# Mapping symptoms to risks
def generate_disease_data(samples=500):
    np.random.seed(42)
    X = []
    y = []
    for _ in range(samples):
        # Generate a symptom vector
        vec = [0] * len(SYMPTOMS_LIST)
        active_count = 0
        
        # Determine risk level based on symptom counts and specific "severe" symptoms
        # Severe: Chest Pain, Shortness of Breath, Blurred Vision
        severe_indices = [9, 10, 18]
        is_severe = False
        
        for i in range(len(SYMPTOMS_LIST)):
            if np.random.rand() > 0.85:
                vec[i] = 1
                active_count += 1
                if i in severe_indices and np.random.rand() > 0.4:
                    is_severe = True
        
        # Risk Class
        if is_severe or active_count > 6:
            risk = "High"
        elif active_count > 3:
            risk = "Medium"
        else:
            risk = "Low"
            
        X.append(vec)
        y.append(risk)
    return np.array(X), np.array(y)

X_train, y_train = generate_disease_data()
rf_disease = RandomForestClassifier(n_estimators=50, random_state=42)
rf_disease.fit(X_train, y_train)

def generate_disease_suggestions(risk, active_symptoms):
    suggestions = []
    
    if not active_symptoms:
        return ["Your current data shows no active symptoms; maintaining a healthy lifestyle is the best prevention; ensure you get 7-8 hours of sleep and balanced nutrition."]

    if risk == "High":
        suggestions.append(f"CRITICAL: Your symptom profile (including {active_symptoms[0]} and {len(active_symptoms)-1} others) aligns with systemic stress; higher risk of severe underlying pathology; you must contact a healthcare professional immediately for a diagnostic evaluation.")
    elif risk == "Medium":
        suggestions.append(f"MODERATE: Multiple symptoms detected ({len(active_symptoms)}); your body is actively fighting a potential infection or inflammation; prioritize complete physical rest and increase fluid intake for the next 48 hours.")
    else:
        suggestions.append(f"LOW: Isolated symptoms detected ({active_symptoms[0]}); typically indicates a minor viral load or seasonal adjustment; monitor for any changes in the next 24 hours to ensure it doesn't escalate.")

    # Symptom-specific advice (Action-oriented)
    if 'Fever' in active_symptoms or 'Chills' in active_symptoms:
        suggestions.append("Body temperature management is key; use lukewarm compresses and ensure you aren't overdressed to help your body regulate heat naturally.")
    
    if 'Chest Pain' in active_symptoms or 'Shortness of Breath' in active_symptoms:
        suggestions.append("Urgent: Respiratory or cardiovascular distress detected; ignore any minor relief and seek emergency care to rule out acute conditions.")

    if 'Fatigue' in active_symptoms:
        suggestions.append("High levels of fatigue detected; your body is diverting all energy to immune defense; stop all physical training and limit screen time for better recovery.")

    extra_tips = [
        "Hydration is critical for thinning mucus and cellular recovery; sip water every 20 minutes.",
        "Ensure your environment is well-ventilated; fresh air reduces the concentration of airborne pathogens.",
        "Track your temperature twice daily to provide accurate data to your doctor if symptoms persist.",
        "Avoid heavy or processed foods; your gut health influences nearly 70% of your immune system efficiency."
    ]
    
    while len(suggestions) < 5:
        tip = random.choice(extra_tips)
        if tip not in suggestions:
            suggestions.append(tip)
            
    return suggestions[:6]

def predict_disease(user_symptoms):
    vec = [0] * len(SYMPTOMS_LIST)
    for idx, sym in enumerate(SYMPTOMS_LIST):
        if sym in user_symptoms:
            vec[idx] = 1
            
    # ML Prediction
    input_data = np.array([vec])
    risk = str(rf_disease.predict(input_data)[0])
    
    suggestions = generate_disease_suggestions(risk, user_symptoms)
    
    # Keeping existing output format but aligning with the "Real ML" request
    # "Disease name" is now mapped to a "Condition Classification"
    condition = f"{risk} Risk Profile"
    
    return condition, suggestions, ["Rest", "Hydration", "Isolation"], ["Stress", "Cold Exposure"], ["Healthy Diet", "Daily Walking"]