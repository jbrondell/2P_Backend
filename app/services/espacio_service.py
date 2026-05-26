from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.espacio_repository import EspacioRepository
from app.repositories.calle_repository import CalleRepository
from app.schemas.schemas import EspacioCreate, EspacioUpdate
from app.models.models import Espacio


class EspacioService:

    def __init__(self, db: Session):
        self.repo = EspacioRepository(db)
        self.calle_repo = CalleRepository(db)

    def listar(self, calle_id: int | None = None) -> list[Espacio]:
        if calle_id is not None:
            if not self.calle_repo.get_by_id(calle_id):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe la calle con id {calle_id}"
                )
            return self.repo.get_by_calle(calle_id)
        return self.repo.get_all()

    def obtener(self, espacio_id: int) -> Espacio:
        espacio = self.repo.get_by_id(espacio_id)
        if not espacio:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Espacio no encontrado")
        return espacio

    def crear(self, data: EspacioCreate) -> Espacio:
        # Verificar que la calle existe
        calle = self.calle_repo.get_by_id(data.calle_id)
        if not calle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe la calle con id {data.calle_id}"
            )
        if not calle.activo:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede crear un espacio en una calle desactivada"
            )
        # Verificar número único en la calle
        if self.repo.get_by_numero_y_calle(data.numero, data.calle_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe el espacio N°{data.numero} en esa calle"
            )
        return self.repo.create(data)

    def actualizar(self, espacio_id: int, data: EspacioUpdate) -> Espacio:
        espacio = self.obtener(espacio_id)
        # Si cambia el número, verificar que no colisione
        nuevo_numero = data.numero if data.numero is not None else espacio.numero
        if nuevo_numero != espacio.numero:
            if self.repo.get_by_numero_y_calle(nuevo_numero, espacio.calle_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Ya existe el espacio N°{nuevo_numero} en esa calle"
                )
        return self.repo.update(espacio, data)

    def eliminar(self, espacio_id: int) -> None:
        espacio = self.obtener(espacio_id)
        if any(o.activa for o in espacio.ocupaciones):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar un espacio con ocupaciones activas"
            )
        self.repo.delete(espacio)

    def desactivar(self, espacio_id: int) -> Espacio:
        espacio = self.obtener(espacio_id)
        if any(o.activa for o in espacio.ocupaciones):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede desactivar un espacio con una ocupación activa"
            )
        from app.schemas.schemas import EspacioUpdate
        return self.repo.update(espacio, EspacioUpdate(activo=False))
