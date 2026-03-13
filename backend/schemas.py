from pydantic import BaseModel, Field
from typing import Optional


# ── Decks ──────────────────────────────────────────────
class DeckCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class DeckOut(BaseModel):
    id: int
    name: str
    created_at: str
    card_count: int = 0


# ── Cards ──────────────────────────────────────────────
class CardCreate(BaseModel):
    front: str = Field(..., min_length=1, max_length=500)
    back: str = Field(..., min_length=1, max_length=500)
    deck_id: int


class CardUpdate(BaseModel):
    front: Optional[str] = Field(None, min_length=1, max_length=500)
    back: Optional[str] = Field(None, min_length=1, max_length=500)
    deck_id: Optional[int] = None


class CardOut(BaseModel):
    id: int
    front: str
    back: str
    deck_id: int
    deck_name: str
    created_at: str


# ── Study session ──────────────────────────────────────
class StudyResult(BaseModel):
    card_id: int
    correct: bool
