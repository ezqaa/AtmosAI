from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.database import get_connection

router = APIRouter(prefix="/places", tags=["geo"])


class PlaceCreate(BaseModel):
    name: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class Place(PlaceCreate):
    id: int


@router.post("", response_model=Place, status_code=201)
def create_place(place: PlaceCreate) -> Place:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO places (name, location)
                VALUES (%s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography)
                RETURNING id
                """,
                (place.name, place.longitude, place.latitude),
            )
            place_id = cursor.fetchone()[0]
        connection.commit()
    return Place(id=place_id, **place.model_dump())


@router.get("", response_model=list[Place])
def list_places() -> list[Place]:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    name,
                    ST_Y(location::geometry) AS latitude,
                    ST_X(location::geometry) AS longitude
                FROM places
                ORDER BY id
                """
            )
            rows = cursor.fetchall()
    return [
        Place(id=row[0], name=row[1], latitude=row[2], longitude=row[3])
        for row in rows
    ]
