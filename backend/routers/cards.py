from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..database import get_connection
from ..schemas import CardCreate, CardUpdate, CardOut

router = APIRouter()


def _card_query(where: str = "", params: tuple = ()):
    sql = """
        SELECT c.id, c.front, c.back, c.deck_id, d.name AS deck_name, c.created_at
        FROM cards c
        JOIN decks d ON d.id = c.deck_id
    """
    if where:
        sql += " WHERE " + where
    sql += " ORDER BY c.created_at DESC"
    return sql, params


@router.get("/", response_model=list[CardOut])
def list_cards(
    deck_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
):
    conditions, params = [], []

    if deck_id is not None:
        conditions.append("c.deck_id = ?")
        params.append(deck_id)

    if search:
        conditions.append("(LOWER(c.front) LIKE ? OR LOWER(c.back) LIKE ?)")
        like = f"%{search.lower()}%"
        params.extend([like, like])

    where = " AND ".join(conditions)
    sql, params = _card_query(where, tuple(params))

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


@router.get("/study", response_model=list[CardOut])
def study_cards(deck_id: Optional[int] = Query(None)):
    """Returns cards in random order for a study session."""
    conditions, params = [], []
    if deck_id is not None:
        conditions.append("c.deck_id = ?")
        params.append(deck_id)

    where = " AND ".join(conditions)
    sql, params = _card_query(where, tuple(params))
    sql = sql.replace("ORDER BY c.created_at DESC", "ORDER BY RANDOM()")

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


@router.post("/", response_model=CardOut, status_code=201)
def create_card(body: CardCreate):
    with get_connection() as conn:
        deck = conn.execute("SELECT id FROM decks WHERE id = ?", (body.deck_id,)).fetchone()
        if not deck:
            raise HTTPException(status_code=404, detail="Mazo no encontrado")

        cur = conn.execute(
            "INSERT INTO cards (front, back, deck_id) VALUES (?, ?, ?) RETURNING id, front, back, deck_id, created_at",
            (body.front, body.back, body.deck_id),
        )
        card = dict(cur.fetchone())
        deck_name = conn.execute("SELECT name FROM decks WHERE id = ?", (body.deck_id,)).fetchone()["name"]

    return {**card, "deck_name": deck_name}


@router.patch("/{card_id}", response_model=CardOut)
def update_card(card_id: int, body: CardUpdate):
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM cards WHERE id = ?", (card_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Tarjeta no encontrada")

        updates = {}
        if body.front is not None:
            updates["front"] = body.front
        if body.back is not None:
            updates["back"] = body.back
        if body.deck_id is not None:
            deck = conn.execute("SELECT id FROM decks WHERE id = ?", (body.deck_id,)).fetchone()
            if not deck:
                raise HTTPException(status_code=404, detail="Mazo no encontrado")
            updates["deck_id"] = body.deck_id

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(
                f"UPDATE cards SET {set_clause} WHERE id = ?",
                (*updates.values(), card_id),
            )

        row = conn.execute("""
            SELECT c.id, c.front, c.back, c.deck_id, d.name AS deck_name, c.created_at
            FROM cards c JOIN decks d ON d.id = c.deck_id
            WHERE c.id = ?
        """, (card_id,)).fetchone()

    return dict(row)


@router.delete("/{card_id}", status_code=204)
def delete_card(card_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT id FROM cards WHERE id = ?", (card_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
        conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
