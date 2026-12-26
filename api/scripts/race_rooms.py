import asyncio
import httpx

URL = "http://localhost:8000/api/events"

PAYLOADS = [
    {
        "title": f"Гонка за аудиторию #{i}",
        "description": "Проверка конкурентного бронирования аудитории",
        "club_id": 1,
        "room_id": 3,
        "starts_at": "2026-12-10T15:00:00+07:00",
        "ends_at": "2026-12-10T17:00:00+07:00",
        "capacity": 10,
    }
    for i in range(1, 4)
]


async def send_request(client: httpx.AsyncClient, idx: int, payload: dict) -> None:
    response = await client.post(URL, json=payload)
    print(f"Запрос #{idx}: статус {response.status_code} -> {response.json()}")


async def main() -> None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        await asyncio.gather(
            *(send_request(client, idx, payload) for idx, payload in enumerate(PAYLOADS, start=1))
        )


if __name__ == "__main__":
    asyncio.run(main())
