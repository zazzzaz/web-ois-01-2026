from fastapi import APIRouter, HTTPException, Path, Response, status

from app import storage
from app.schemas import Club, ClubCreate, ClubUpdate, ErrorResponse, Room

router = APIRouter(prefix="/api", tags=["Справочники"])


def _is_club_name_taken(name: str, exclude_id: int | None = None) -> bool:
    normalized = name.casefold()
    for cid, club in storage.CLUBS.items():
        if exclude_id is not None and cid == exclude_id:
            continue
        if club["name"].casefold() == normalized:
            return True
    return False


@router.get("/clubs", response_model=list[Club], summary="Клубы")
def list_clubs():
    return list(storage.CLUBS.values())


@router.get(
    "/clubs/{club_id}",
    response_model=Club,
    responses={404: {"model": ErrorResponse, "description": "Клуб не найден"}},
    summary="Один клуб",
)
def get_club(club_id: int = Path(description="Идентификатор клуба", examples=[1])):
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    return club


@router.post(
    "/clubs",
    response_model=Club,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Клуб с таким названием уже существует"},
        422: {"model": ErrorResponse, "description": "Ошибка валидации названия"},
    },
    summary="Создать клуб",
    description="Создаёт новый клуб, если название уникально (проверка выполняется без учёта регистра).",
)
def create_club(payload: ClubCreate):
    if _is_club_name_taken(payload.name):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Клуб с названием «{payload.name}» уже существует",
        )

    new_id = storage.next_club_id()
    club = {"id": new_id, "name": payload.name}
    storage.CLUBS[new_id] = club
    return club


@router.patch(
    "/clubs/{club_id}",
    response_model=Club,
    responses={
        404: {"model": ErrorResponse, "description": "Клуб не найден"},
        409: {"model": ErrorResponse, "description": "Клуб с таким названием уже существует"},
        422: {"model": ErrorResponse, "description": "Ошибка валидации названия"},
    },
    summary="Переименовать клуб",
    description="Обновляет название существующего клуба с проверкой уникальности без учёта регистра.",
)
def update_club(
    payload: ClubUpdate,
    club_id: int = Path(description="Идентификатор клуба", examples=[1]),
):
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")

    if _is_club_name_taken(payload.name, exclude_id=club_id):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Клуб с названием «{payload.name}» уже существует",
        )

    club["name"] = payload.name
    return club


@router.delete(
    "/clubs/{club_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Клуб не найден"},
        409: {"model": ErrorResponse, "description": "Нельзя удалить клуб, у которого есть мероприятия"},
    },
    summary="Удалить клуб",
    description="Удаляет клуб, если к нему не привязано ни одного мероприятия.",
)
def delete_club(club_id: int = Path(description="Идентификатор клуба", examples=[3])):
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")

    events_count = sum(1 for ev in storage.EVENTS.values() if ev["club_id"] == club_id)
    if events_count > 0:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Нельзя удалить клуб: у него есть мероприятия ({events_count} шт.)",
        )

    del storage.CLUBS[club_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/rooms", response_model=list[Room], summary="Аудитории")
def list_rooms():
    return list(storage.ROOMS.values())
