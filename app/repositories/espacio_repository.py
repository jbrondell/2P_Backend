from sqlalchemy.orm import Session
from app.models.models import Espacio
from app.schemas.schemas import EspacioCreate, EspacioUpdate
from typing import Optional


class EspacioRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Espacio]:
        return self.db.query(Espacio).all()

    def get_by_id(self, espacio_id: int) -> Optional[Espacio]:
        return self.db.query(Espacio).filter(Espacio.id == espacio_id).first()

    def get_by_numero_y_calle(self, numero: int, calle_id: int) -> Optional[Espacio]:
        return (
            self.db.query(Espacio)
            .filter(Espacio.numero == numero, Espacio.calle_id == calle_id)
            .first()
        )

    def get_by_calle(self, calle_id: int) -> list[Espacio]:
        return self.db.query(Espacio).filter(Espacio.calle_id == calle_id).all()

    def create(self, data: EspacioCreate) -> Espacio:
        espacio = Espacio(**data.model_dump())
        self.db.add(espacio)
        self.db.commit()
        self.db.refresh(espacio)
        return espacio

    def update(self, espacio: Espacio, data: EspacioUpdate) -> Espacio:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(espacio, field, value)
        self.db.commit()
        self.db.refresh(espacio)
        return espacio

    def delete(self, espacio: Espacio) -> None:
        self.db.delete(espacio)
        self.db.commit()
