import numpy as np
import random
from sklearn.ensemble import RandomForestClassifier

SYMPTOMS_LIST = [
    'Fever', 'Cough', 'Headache', 'Fatigue', 'Sore Throat',
    'Runny Nose', 'Body Ache', 'Nausea', 'Dizziness', 'Chest Pain',
    'Shortness of Breath', 'Sneezing', 'Chills', 'Vomiting', 'Diarrhea',
    'Loss of Appetite', 'Joint Pain', 'Rash', 'Blurred Vision', 'Frequent Urination'
]

DISEASES = [
    'Flu',
    'Cold',
    'Migraine',
    'Food Poisoning',
    'Viral Infection'
]

# --- DISEASE DATASET (ML TRAINING) ---
def generate_disease_data(samples=600):
    np.random.seed(42)
    X = []
    y = []
    
    # Symptom mappings for diseases
    disease_profiles = {
        'Flu': ['Fever', 'Cough', 'Fatigue', 'Body Ache', 'Chills'],
        'Cold': ['Cough', 'Sore Throat', 'Runny Nose', 'Sneezing'],
        'Migraine': ['Headache', 'Nausea', 'Dizziness', 'Blurred Vision'],
        'Food Poisoning': ['Nausea', 'Vomiting', 'Diarrhea', 'Body Ache', 'Loss of Appetite'],
        'Viral Infection': ['Fever', 'Fatigue', 'Joint Pain', 'Loss of Appetite']
    }

    for _ in range(samples):
        # Pick a target disease
        target_disease = random.choice(DISEASES)
        profile = disease_profiles[target_disease]
        
        vec = [0] * len(SYMPTOMS_LIST)
        
        # Activate primary symptoms with high probability
        for sym in profile:
            idx = SYMPTOMS_LIST.index(sym)
            if np.random.rand() > 0.1: # 90% chance for core symptoms
                vec[idx] = 1
                
        # Add random noise (unrelated symptoms)
        for i in range(len(SYMPTOMS_LIST)):
            if SYMPTOMS_LIST[i] not in profile:
                if np.random.rand() > 0.95: # 5% chance for noise
                    vec[i] = 1
        
        X.append(vec)
        y.append(target_disease)
        
    return np.array(X), np.array(y)

X_train, y_train = generate_disease_data()
rf_disease = RandomForestClassifier(n_estimators=100, random_state=42)
rf_disease.fit(X_train, y_train)

def generate_disease_suggestions(disease, risk):
    # Base suggestions per disease (Dynamic)
    disease_suggestions = {
        'Flu': [
            "Ensure complete bed rest for at least 3-5 days.",
            "Stay hydrated with water, herbal teas, and electrolyte solutions.",
            "Use a humidifier to keep the air moist and ease breathing.",
            "Monitor your temperature regularly and use warm salt water gargles.",
            "Avoid cold drinks and exposure to sudden temperature changes."
        ],
        'Cold': [
            "Perform steam inhalation twice daily to clear nasal passages.",
            "Drink plenty of warm fluids like ginger tea or soup.",
            "Gargle with warm salt water to soothe a sore throat.",
            "Maintain proper hand hygiene to prevent spreading the virus.",
            "Ensure you get adequate rest to help your immune system."
        ],
        'Migraine': [
            "Rest in a quiet, dark, and cool room immediately.",
            "Limit screen time (phones, laptops, TV) as light triggers pain.",
            "Apply a cold compress or ice pack to your forehead or neck.",
            "Practice deep breathing or meditation to reduce stress levels.",
            "Ensure consistent sleep patterns and avoid skipped meals."
        ],
        'Food Poisoning': [
            "Prioritize rehydration with ORS or coconut water to prevent fluid loss.",
            "Stick to the BRAT diet (Bananas, Rice, Applesauce, Toast) for 24 hours.",
            "Avoid dairy, caffeine, spicy foods, and outside food entirely.",
            "Get plenty of rest as your body clears the toxins.",
            "Consult a doctor if vomiting or diarrhea persists for over 24 hours."
        ],
        'Viral Infection': [
            "Focus on immune-boosting foods rich in Vitamin C and Zinc.",
            "Keep your body warm and avoid any strenuous physical activity.",
            "Drink warm liquids and stay in a well-ventilated room.",
            "Avoid self-medicating; follow a professional diagnostic path.",
            "Monitor for any new symptoms like rashes or respiratory distress."
        ]
    }
    
    suggestions = disease_suggestions.get(disease, [
        "Consult a healthcare professional for a detailed evaluation.",
        "Ensure adequate hydration and rest.",
        "Monitor your symptoms closely over the next 24 hours.",
        "Maintain a healthy diet and avoid processed foods.",
        "Keep a log of your symptoms to provide to your doctor."
    ])
    
    # Generic AI reinforcement tips
    extra_tips = [
        "Fresh air and ventilation help reduce pathogen concentration.",
        "Maintain a 7-8 hour sleep cycle to support white blood cell production.",
        "Double your intake of Vitamin C-rich fruits during recovery.",
        "Avoid alcohol and smoking as they suppress immune response."
    ]
    
    # Ensure variety and at least 5 suggestions
    while len(suggestions) < 6:
        tip = random.choice(extra_tips)
        if tip not in suggestions:
            suggestions.append(tip)
            
    return suggestions[:6]

def predict_disease(user_symptoms):
    if not user_symptoms:
        return "Unknown", ["Please select symptoms to get a prediction"], "Low", [], [], []

    vec = [0] * len(SYMPTOMS_LIST)
    for idx, sym in enumerate(SYMPTOMS_LIST):
        if sym in user_symptoms:
            vec[idx] = 1
            
    # ML Prediction
    input_data = np.array([vec])
    disease = str(rf_disease.predict(input_data)[0])
    
    # Risk Logic (Dynamic based on symptom counts and specific severe symptoms)
    active_count = len(user_symptoms)
    severe_indices = [9, 10, 18] # Chest Pain, Shortness of Breath, Blurred Vision
    severe_present = any(SYMPTOMS_LIST[i] in user_symptoms for i in severe_indices)
    
    if severe_present or active_count > 6:
        risk = "High"
    elif active_count > 3:
        risk = "Medium"
    else:
        risk = "Low"
        
    suggestions = generate_disease_suggestions(disease, risk)
    
    # Categorizing into specific lists for the original UI support
    precautions = suggestions[:3]
    dos = [suggestions[3], suggestions[4]]
    donts = [suggestions[5]] if len(suggestions) > 5 else ["Avoid self-diagnosis"]
    lifestyle = ["Maintain a light diet", "Ensure 8 hours of sleep"]
    
    return disease, suggestions, risk, precautions, dos, donts, lifestyle