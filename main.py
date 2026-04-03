from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI(title="API Предметов")

DATA_FILE = "subjects.json"

# Модель предмета
class Subject(BaseModel):
    id: Optional[int] = None  # ID генерируется на сервере
    name: str
    hours_per_week: int
    teacher: str

# Вспомогательные функции для работы с JSON
def load_subjects() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_subjects(subjects: List[dict]):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(subjects, f, ensure_ascii=False, indent=2)

# GET всех предметов + сортировка
@app.get("/subjects", response_model=List[Subject])
def get_subjects(sorting: Optional[str] = Query(None, description="asc или desc по названию предмета")):
    subjects = load_subjects()
    
    if sorting == "asc":
        subjects.sort(key=lambda x: x["name"].lower())
    elif sorting == "desc":
        subjects.sort(key=lambda x: x["name"].lower(), reverse=True)
    
    return subjects

# POST — создать новый предмет
@app.post("/subjects", response_model=Subject, status_code=201)
def create_subject(subject: Subject):
    subjects = load_subjects()
    new_id = max((s.get("id", 0) for s in subjects), default=0) + 1
    
    subject_dict = subject.model_dump()  # В Pydantic v1 используйте .dict()
    subject_dict["id"] = new_id
    subjects.append(subject_dict)
    save_subjects(subjects)
    
    return subject_dict

# PUT — обновить предмет по id
@app.put("/subjects/{subject_id}", response_model=Subject)
def update_subject(subject_id: int, subject: Subject):
    subjects = load_subjects()
    for i, existing in enumerate(subjects):
        if existing["id"] == subject_id:
            subject_dict = subject.model_dump()
            subject_dict["id"] = subject_id
            subjects[i] = subject_dict
            save_subjects(subjects)
            return subject_dict
    
    raise HTTPException(404, detail="Предмет не найден")

# DELETE — удалить предмет
@app.delete("/subjects/{subject_id}")
def delete_subject(subject_id: int):
    subjects = load_subjects()
    for i, subject in enumerate(subjects):
        if subject["id"] == subject_id:
            del subjects[i]
            save_subjects(subjects)
            return {"message": "Предмет удален успешно"}
    
    raise HTTPException(404, detail="Предмет не найден")

@app.get("/")
def root():
    return {"message": "API предметов университета. Перейдите в /docs для Swagger."}
