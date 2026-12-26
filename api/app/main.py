from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="WEB-ОИС API",
    description="API студенческой афиши мероприятий",
    version="0.1.0"
)

EVENTS = [
    {"id": 1, "title": "Как устроен поиск Яндекса", "club": "IT-клуб", "room": "Аудитория 203"},
    {"id": 2, "title": "Турнир по шахматам", "club": "Шахматный клуб", "room": "Аудитория 311"}
]


CLUBS = [
    {
        "id": 1,
        "name": "Фитнес-клуб «Атлет»",
        "address": "ул. Республики, 45",
        "description": "Клуб с тренажёрным залом, зоной кроссфита и студией йоги.",
    },
    {
        "id": 2,
        "name": "Спортклуб «Олимп»",
        "address": "ул. Мельникайте, 102",
        "description": "Групповые силовые тренировки, стретчинг и функциональный тренинг.",
    },
    {
        "id": 3,
        "name": "Студия движения «Баланс»",
        "address": "ул. Ленина, 18",
        "description": "Залы для пилатеса, растяжки, танцев и мягкого фитнеса.",
    },
]

ROOMS = [
    {
        "id": 1,
        "name": "Большой зал групповых программ",
        "building": "Фитнес-клуб «Атлет», 2 этаж",
        "capacity": 20,
    },
    {
        "id": 2,
        "name": "Студия йоги и пилатеса",
        "building": "Фитнес-клуб «Атлет», 3 этаж",
        "capacity": 12,
    },
    {
        "id": 3,
        "name": "Зона функционального тренинга",
        "building": "Спортклуб «Олимп», 1 этаж",
        "capacity": 15,
    },
]

@app.get("/api/health")
def health():
    return { "status": "ok" }

@app.get("/api/events")
def list_events():
    return EVENTS

@app.get("/api/events/{event_id}")
def get_event(event_id: int):
    for event in EVENTS:
        if event["id"] == event_id:
            return event
    raise HTTPException(status_code=404, detail="Мероприятие не найдено")


@app.get("/api/clubs")
def list_clubs():
    return CLUBS


@app.get("/api/clubs/{club_id}")
def get_club(club_id: int):
    for club in CLUBS:
        if club["id"] == club_id:
            return club
    raise HTTPException(status_code=404, detail=f"Фитнес-клуб с id={club_id} не найден")


@app.get("/api/rooms")
def list_rooms():
    return ROOMS