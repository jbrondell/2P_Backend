from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.schemas import VehiculoCreate, VehiculoResponse, VehiculoUpdate
from app.services.vehiculo_service import VehiculoService

router = APIRouter(prefix="/vehiculos", tags=["Vehículos"])


@router.get("/", response_model=list[VehiculoResponse])
def listar_vehiculos(
    solo_activos: bool = Query(False),
    patente: str | None = Query(None),
    db: Session = Depends(get_db)
):
    service = VehiculoService(db)
    if patente:
        return [service.obtener_por_patente(patente)]
    return service.listar(solo_activos=solo_activos)


@router.get("/{vehiculo_id}", response_model=VehiculoResponse)
def obtener_vehiculo(vehiculo_id: int, db: Session = Depends(get_db)):
    return VehiculoService(db).obtener(vehiculo_id)


@router.post("/", response_model=VehiculoResponse, status_code=status.HTTP_201_CREATED)
def crear_vehiculo(data: VehiculoCreate, db: Session = Depends(get_db)):
    return VehiculoService(db).crear(data)


@router.put("/{vehiculo_id}", response_model=VehiculoResponse)
def actualizar_vehiculo(vehiculo_id: int, data: VehiculoUpdate, db: Session = Depends(get_db)):
    return VehiculoService(db).actualizar(vehiculo_id, data)


@router.patch("/{vehiculo_id}/desactivar", response_model=VehiculoResponse)
def desactivar_vehiculo(vehiculo_id: int, db: Session = Depends(get_db)):
    return VehiculoService(db).desactivar(vehiculo_id)


@router.delete("/{vehiculo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_vehiculo(vehiculo_id: int, db: Session = Depends(get_db)):
    VehiculoService(db).eliminar(vehiculo_id)
