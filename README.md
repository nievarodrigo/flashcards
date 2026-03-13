# flash.cards

Sistema de tarjetas flash para memorización, construido con **FastAPI** + **SQLite** + frontend vanilla.

## Estructura

```
flashcards/
├── backend/
│   ├── main.py          # App FastAPI + CORS + serve frontend
│   ├── database.py      # Conexión SQLite e inicialización
│   ├── schemas.py       # Modelos Pydantic
│   └── routers/
│       ├── cards.py     # CRUD tarjetas + endpoint de estudio
│       └── decks.py     # CRUD mazos
├── frontend/
│   └── index.html       # UI completa (vanilla JS)
├── run.py               # Entry point
├── requirements.txt
└── .gitignore
```

## Instalación

```bash
# 1. Clonar el repo
git clone https://github.com/tu-usuario/flashcards.git
cd flashcards

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Correr
python run.py
```

Abrí el navegador en **http://localhost:8000**

## API

La documentación interactiva está disponible en **http://localhost:8000/docs** (Swagger UI).

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/decks/` | Listar mazos |
| POST | `/api/decks/` | Crear mazo |
| DELETE | `/api/decks/{id}` | Eliminar mazo |
| GET | `/api/cards/` | Listar tarjetas (con filtros) |
| GET | `/api/cards/study` | Tarjetas en orden aleatorio |
| POST | `/api/cards/` | Crear tarjeta |
| PATCH | `/api/cards/{id}` | Editar tarjeta |
| DELETE | `/api/cards/{id}` | Eliminar tarjeta |

## Atajos de teclado

| Tecla | Acción |
|-------|--------|
| `Espacio` / `↑` | Girar tarjeta |
| `→` | Marcar como correcta |
| `←` | Marcar como incorrecta |
