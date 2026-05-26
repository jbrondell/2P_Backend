from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.models import Vehiculo
from app.repositories.vehiculo_repository import VehiculoRepository
from app.schemas.schemas import VehiculoCreate, VehiculoUpdate


class VehiculoService:

    def __init__(self, db: Session):
        self.repo = VehiculoRepository(db)

    def listar(self, solo_activos: bool = False) -> list[Vehiculo]:
        return self.repo.get_all(solo_activos=solo_activos)

    def obtener(self, vehiculo_id: int) -> Vehiculo:
        vehiculo = self.repo.get_by_id(vehiculo_id)
        if not vehiculo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehículo no encontrado")
        return vehiculo

    def obtener_por_patente(self, patente: str) -> Vehiculo:
        vehiculo = self.repo.get_by_patente(patente)
        if not vehiculo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehículo no encontrado")
        return vehiculo

    def crear(self, data: VehiculoCreate) -> Vehiculo:
        if self.repo.get_by_patente(data.patente):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe un vehículo con patente '{data.patente}'"
            )
        return self.repo.create(data)

    def obtener_o_crear_por_patente(self, patente: str) -> Vehiculo:
        patente_normalizada = patente.strip().upper()
        vehiculo = self.repo.get_by_patente(patente_normalizada)
        if vehiculo:
            return vehiculo
        return self.repo.create(VehiculoCreate(patente=patente_normalizada))

    def actualizar(self, vehiculo_id: int, data: VehiculoUpdate) -> Vehiculo:
        vehiculo = self.obtener(vehiculo_id)
        if data.patente and data.patente != vehiculo.patente:
            if self.repo.get_by_patente(data.patente):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Ya existe un vehículo con patente '{data.patente}'"
                )
        return self.repo.update(vehiculo, data)

    def desactivar(self, vehiculo_id: int) -> Vehiculo:
        vehiculo = self.obtener(vehiculo_id)
        if any(o.activa for o in vehiculo.ocupaciones):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede desactivar un vehículo con ocupaciones activas o programadas"
            )
        return self.repo.update(vehiculo, VehiculoUpdate(activo=False))

    def eliminar(self, vehiculo_id: int) -> None:
        vehiculo = self.obtener(vehiculo_id)
        if vehiculo.ocupaciones:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar un vehículo con historial de ocupaciones"
            )
        self.repo.delete(vehiculo)
