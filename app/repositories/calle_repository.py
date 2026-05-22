from sqlalchemy.orm import Session
from app.models.models import Calle
from app.schemas.schemas import CalleCreate, CalleUpdate
from typing import Optional


class CalleRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Calle]:
        return self.db.query(Calle).all()

    def get_by_id(self, calle_id: int) -> Optional[Calle]:
        return self.db.query(Calle).filter(Calle.id == calle_id).first()

    def get_by_nombre(self, nombre: str) -> Optional[Calle]:
        return self.db.query(Calle).filter(Calle.nombre == nombre).first()

    def create(self, data: CalleCreate) -> Calle:
        calle = Calle(**data.model_dump())
        self.db.add(calle)
        self.db.commit()
        self.db.refresh(calle)
        return calle

    def update(self, calle: Calle, data: CalleUpdate) -> Calle:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(calle, field, value)
        self.db.commit()
        self.db.refresh(calle)
        return calle

    def delete(self, calle: Calle) -> None:
        self.db.delete(calle)
        self.db.commit()
