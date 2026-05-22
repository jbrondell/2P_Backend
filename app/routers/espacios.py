from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.espacio_service import EspacioService
from app.schemas.schemas import EspacioCreate, EspacioUpdate, EspacioResponse

router = APIRouter(prefix="/espacios", tags=["Espacios"])


@router.get("/", response_model=list[EspacioResponse])
def listar_espacios(calle_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    return EspacioService(db).listar(calle_id=calle_id)


@router.get("/{espacio_id}", response_model=EspacioResponse)
def obtener_espacio(espacio_id: int, db: Session = Depends(get_db)):
    return EspacioService(db).obtener(espacio_id)


@router.post("/", response_model=EspacioResponse, status_code=status.HTTP_201_CREATED)
def crear_espacio(data: EspacioCreate, db: Session = Depends(get_db)):
    return EspacioService(db).crear(data)


@router.put("/{espacio_id}", response_model=EspacioResponse)
def actualizar_espacio(espacio_id: int, data: EspacioUpdate, db: Session = Depends(get_db)):
    return EspacioService(db).actualizar(espacio_id, data)


@router.patch("/{espacio_id}/desactivar", response_model=EspacioResponse)
def desactivar_espacio(espacio_id: int, db: Session = Depends(get_db)):
    return EspacioService(db).desactivar(espacio_id)


@router.delete("/{espacio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_espacio(espacio_id: int, db: Session = Depends(get_db)):
    EspacioService(db).eliminar(espacio_id)
