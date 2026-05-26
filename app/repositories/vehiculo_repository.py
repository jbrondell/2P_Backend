from typing import Optional

from sqlalchemy.orm import Session

from app.models.models import Vehiculo
from app.schemas.schemas import VehiculoCreate, VehiculoUpdate


class VehiculoRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, solo_activos: bool = False) -> list[Vehiculo]:
        query = self.db.query(Vehiculo)
        if solo_activos:
            query = query.filter(Vehiculo.activo == True)
        return query.order_by(Vehiculo.patente.asc()).all()

    def get_by_id(self, vehiculo_id: int) -> Optional[Vehiculo]:
        return self.db.query(Vehiculo).filter(Vehiculo.id == vehiculo_id).first()

    def get_by_patente(self, patente: str) -> Optional[Vehiculo]:
        return (
            self.db.query(Vehiculo)
            .filter(Vehiculo.patente == patente.strip().upper())
            .first()
        )

    def create(self, data: VehiculoCreate) -> Vehiculo:
        vehiculo = Vehiculo(**data.model_dump())
        self.db.add(vehiculo)
        self.db.commit()
        self.db.refresh(vehiculo)
        return vehiculo

    def update(self, vehiculo: Vehiculo, data: VehiculoUpdate) -> Vehiculo:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(vehiculo, field, value)
        self.db.commit()
        self.db.refresh(vehiculo)
        return vehiculo

    def delete(self, vehiculo: Vehiculo) -> None:
        self.db.delete(vehiculo)
        self.db.commit()
