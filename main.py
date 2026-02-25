from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI(title="API Расписания занятий")

DATA_FILE = "lessons.json"

# Модель занятия (на основе твоих требований)
class Lesson(BaseModel):
    id: int
    group: str              # группа (или список групп через запятую)
    audience: str
    teacher: str
    start_time: str         # "08:30", "10:00" и т.д.
    end_time: str
    subject: str            # название дисциплины

# Вспомогательные функции для работы с JSON
def load_lessons() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_lessons(lessons: List[dict]):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(lessons, f, ensure_ascii=False, indent=2)

# Валидация времени начала (бизнес-правило)
def validate_start_time(time_str: str):
    valid = ["08:30", "10:00", "11:50", "13:20", "14:50"]
    if time_str not in valid:
        raise HTTPException(400, detail=f"Недопустимое время начала: {time_str}. Допустимые: {', '.join(valid)}")

# GET всех занятий + sorting
@app.get("/lessons", response_model=List[Lesson])
def get_lessons(sorting: Optional[str] = Query(None, description="asc или desc по названию дисциплины")):
    lessons = load_lessons()
    
    if sorting == "asc":
        lessons.sort(key=lambda x: x["subject"].lower())
    elif sorting == "desc":
        lessons.sort(key=lambda x: x["subject"].lower(), reverse=True)
    
    return lessons

# POST — создать новое занятие
@app.post("/lessons", response_model=Lesson, status_code=201)
def create_lesson(lesson: Lesson):
    validate_start_time(lesson.start_time)
    
    lessons = load_lessons()
    new_id = max((l["id"] for l in lessons), default=0) + 1
    lesson_dict = lesson.dict()
    lesson_dict["id"] = new_id
    lessons.append(lesson_dict)
    save_lessons(lessons)
    
    return lesson_dict

# PUT — обновить занятие по id
@app.put("/lessons/{lesson_id}", response_model=Lesson)
def update_lesson(lesson_id: int, lesson: Lesson):
    validate_start_time(lesson.start_time)
    
    lessons = load_lessons()
    for i, existing in enumerate(lessons):
        if existing["id"] == lesson_id:
            lesson_dict = lesson.dict()
            lesson_dict["id"] = lesson_id
            lessons[i] = lesson_dict
            save_lessons(lessons)
            return lesson_dict
    
    raise HTTPException(404, detail="Занятие не найдено")

# DELETE — удалить занятие
@app.delete("/lessons/{lesson_id}")
def delete_lesson(lesson_id: int):
    lessons = load_lessons()
    for i, lesson in enumerate(lessons):
        if lesson["id"] == lesson_id:
            del lessons[i]
            save_lessons(lessons)
            return {"message": "Занятие удалено успешно"}
    
    raise HTTPException(404, detail="Занятие не найдено")

@app.get("/")
def root():
    return {"message": "API расписания университета. Перейдите в /docs для Swagger."}