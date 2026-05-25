from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.calle_repository import CalleRepository
from app.schemas.schemas import CalleCreate, CalleUpdate
from app.models.models import Calle


class CalleService:

    def __init__(self, db: Session):
        self.repo = CalleRepository(db)

    def listar(self) -> list[Calle]:
        return self.repo.get_all()

    def obtener(self, calle_id: int) -> Calle:
        calle = self.repo.get_by_id(calle_id)
        if not calle:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calle no encontrada")
        return calle

    def crear(self, data: CalleCreate) -> Calle:
        if self.repo.get_by_nombre(data.nombre):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe una calle con el nombre '{data.nombre}'"
            )
        return self.repo.create(data)

    def actualizar(self, calle_id: int, data: CalleUpdate) -> Calle:
        calle = self.obtener(calle_id)
        if data.nombre and data.nombre != calle.nombre:
            if self.repo.get_by_nombre(data.nombre):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Ya existe una calle con el nombre '{data.nombre}'"
                )
        return self.repo.update(calle, data)

    def eliminar(self, calle_id: int) -> None:
        calle = self.obtener(calle_id)
        if calle.espacios:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar una calle que tiene espacios asociados"
            )
        self.repo.delete(calle)
    
    def desactivar(self, calle_id:int):
        calle = self.obtener(calle_id)
        calle = self.repo.update(calle, CalleUpdate(activo=False))
        return { "message": f"Calle {calle.nombre} desactivada exitosamente."  }