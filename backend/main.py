from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from schema import Student, StudentBatch, Finance, Disease

from models.student_model import predict_student
from models.finance_model import analyze_finance
from models.disease_model import predict_disease

app = FastAPI()

# 🔥 CORS (Required for React connection)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Zentrix Backend Running 🚀"}

# 🎓 STUDENT
@app.post("/predict/student")
def predict_student_endpoint(data: Student, x_user_id: Optional[str] = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header missing")
    
    # Backend Validation
    if data.attendance > 100:
        raise HTTPException(status_code=400, detail="Attendance cannot exceed 100%")
    if data.studyHours > 24:
        raise HTTPException(status_code=400, detail="Study hours cannot exceed 24")
    if data.marks > data.maxMarks:
        raise HTTPException(status_code=400, detail="Marks cannot exceed max marks")

    try:
        prediction_result = predict_student(data.marks, data.maxMarks, data.attendance, data.studyHours, data.subject)
        
        student_record = data.dict()
        student_record.update(prediction_result)
        
        return student_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 🎓 STUDENT BATCH
@app.post("/predict/student/batch")
def predict_student_batch(batch: StudentBatch, x_user_id: Optional[str] = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header missing")
    
    if not batch.students:
         raise HTTPException(status_code=400, detail="Empty student list")

    results = []
    for data in batch.students:
        try:
            # Skip invalid rows safely if needed, or pre-validate
            if data.attendance > 100 or data.studyHours > 24 or data.marks > data.maxMarks:
                continue # Skip invalid row
                
            prediction_result = predict_student(data.marks, data.maxMarks, data.attendance, data.studyHours, data.subject)
            student_record = data.dict()
            student_record.update(prediction_result)
            results.append(student_record)
        except Exception:
            continue # Skip row on engine error
            
    return results

# 💰 FINANCE
@app.post("/predict/finance")
def finance(data: Finance, x_user_id: Optional[str] = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header missing")
    try:
        analysis_result = analyze_finance(data.income, data.expenses)
        return analysis_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 🏥 DISEASE
@app.post("/predict/disease")
def disease(data: Disease, x_user_id: Optional[str] = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header missing")
    try:
        disease_name, suggestions, risk, precautions, dos, donts, lifestyle = predict_disease(data.symptoms)
        result = {
            "disease": disease_name,
            "prediction": disease_name,
            "risk": risk,
            "suggestions": suggestions,
            "precautions": precautions,
            "dos": dos,
            "donts": donts,
            "lifestyle": lifestyle
        }
        return result
    except Exception as e:
        print(f"Disease Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))