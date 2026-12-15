from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List
import models
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Лабораторная работа №3 — API футболистов",
    description="REST API с операциями CRUD"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class PlayerCreate(BaseModel):
    имя: str = Field(..., alias="name")
    команда: str = Field(..., alias="team")
    позиция: str = Field(..., alias="position")
    голы: int = Field(0, alias="goals")

    class Config:
        populate_by_name = True

class PlayerResponse(BaseModel):
    id: int
    имя: str = Field(..., alias="name")
    команда: str = Field(..., alias="team")
    позиция: str = Field(..., alias="position")
    голы: int = Field(..., alias="goals")

    class Config:
        from_attributes = True
        populate_by_name = True

@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    if db.query(models.Player).count() == 0:
        test_players = [
            models.Player(name="Эрлинг Холанд", team="Манчестер Сити", position="Нападающий", goals=36),
            models.Player(name="Килиан Мбаппе", team="Реал Мадрид", position="Нападающий", goals=28),
            models.Player(name="Джуд Беллингем", team="Реал Мадрид", position="Полузащитник", goals=19),
            models.Player(name="Винисиус Жуниор", team="Реал Мадрид", position="Нападающий", goals=15),
            models.Player(name="Родри", team="Манчестер Сити", position="Полузащитник", goals=8),
            models.Player(name="Букайо Сака", team="Арсенал", position="Полузащитник", goals=16),
            models.Player(name="Гарри Кейн", team="Бавария", position="Нападающий", goals=36),
            models.Player(name="Ламин Ямаль", team="Барселона", position="Нападающий", goals=9),
        ]
        db.add_all(test_players)
        db.commit()
    db.close()

@app.get("/players", response_model=List[PlayerResponse], summary="Получить список всех футболистов")
def get_all_players(db: Session = Depends(get_db)):
    return db.query(models.Player).all()

@app.get("/players/{player_id}", response_model=PlayerResponse, summary="Получить футболиста по ID")
def get_player(player_id: int, db: Session = Depends(get_db)):
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Футболист не найден")
    return player

@app.post("/players", response_model=PlayerResponse, summary="Добавить нового футболиста")
def create_player(player: PlayerCreate, db: Session = Depends(get_db)):
    db_player = models.Player(
        name=player.имя,
        team=player.команда,
        position=player.позиция,
        goals=player.голы
    )
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

@app.delete("/players/{player_id}", summary="Удалить футболиста")
def delete_player(player_id: int, db: Session = Depends(get_db)):
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Футболист не найден")
    db.delete(player)
    db.commit()
    return {"сообщение": "Футболист успешно удалён"}