from fastapi import APIRouter

router = APIRouter(prefix="/subjects", tags=["subjects"])

subjects = [
    {
        "name": "Математика",
        "hours_per_week": 5,
        "teacher": "Иванов И.И."
    },
    {
        "name": "Физика",
        "hours_per_week": 3,
        "teacher": "Петрова А.С."
    },
    {
        "name": "История",
        "hours_per_week": 2,
        "teacher": "Сидоров В.В."
    },
    {
        "name": "Литература",
        "hours_per_week": 4,
        "teacher": "Кузнецова Е.М."
    },
    {
        "name": "Английский язык",
        "hours_per_week": 3,
        "teacher": "Смирнова О.П."
    },
    {
        "name": "Химия",
        "hours_per_week": 2,
        "teacher": "Волков Д.А."
    },
    {
        "name": "Биология",
        "hours_per_week": 2,
        "teacher": "Новикова Т.С."
    }
]

# Получить список всех предметов
@router.get("/")
async def get_subjects():
    return {
        "subjects": subjects,
        "total": len(subjects)
    }
