from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.calle_service import CalleService
from app.schemas.schemas import CalleCreate, CalleUpdate, CalleResponse

router = APIRouter(prefix="/calles", tags=["Calles"])


@router.get("/", response_model=list[CalleResponse])
def listar_calles(db: Session = Depends(get_db)):
    return CalleService(db).listar()


@router.get("/{calle_id}", response_model=CalleResponse)
def obtener_calle(calle_id: int, db: Session = Depends(get_db)):
    return CalleService(db).obtener(calle_id)


@router.post("/", response_model=CalleResponse, status_code=status.HTTP_201_CREATED)
def crear_calle(data: CalleCreate, db: Session = Depends(get_db)):
    return CalleService(db).crear(data)


@router.put("/{calle_id}", response_model=CalleResponse)
def actualizar_calle(calle_id: int, data: CalleUpdate, db: Session = Depends(get_db)):
    return CalleService(db).actualizar(calle_id, data)


@router.delete("/{calle_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_calle(calle_id: int, db: Session = Depends(get_db)):
    CalleService(db).eliminar(calle_id)

@router.patch("/{calle_id}/desactivar")
def desactivar_calle(calle_id: int, db:Session = Depends(get_db)):
    return CalleService(db).desactivar(calle_id)