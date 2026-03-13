from fastapi import APIRouter, HTTPException
from ..database import get_connection
from ..schemas import DeckCreate, DeckOut

router = APIRouter()


@router.get("/", response_model=list[DeckOut])
def list_decks():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT d.id, d.name, d.created_at,
                   COUNT(c.id) AS card_count
            FROM decks d
            LEFT JOIN cards c ON c.deck_id = d.id
            GROUP BY d.id
            ORDER BY d.name
        """).fetchall()
    return [dict(r) for r in rows]


@router.post("/", response_model=DeckOut, status_code=201)
def create_deck(body: DeckCreate):
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM decks WHERE name = ?", (body.name,)
        ).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="El mazo ya existe")

        cur = conn.execute(
            "INSERT INTO decks (name) VALUES (?) RETURNING id, name, created_at",
            (body.name,),
        )
        row = cur.fetchone()
    return {**dict(row), "card_count": 0}


@router.delete("/{deck_id}", status_code=204)
def delete_deck(deck_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT id FROM decks WHERE id = ?", (deck_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Mazo no encontrado")
        # Prevent deleting if it's the last deck
        count = conn.execute("SELECT COUNT(*) FROM decks").fetchone()[0]
        if count <= 1:
            raise HTTPException(status_code=400, detail="No podés eliminar el único mazo")
        conn.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
