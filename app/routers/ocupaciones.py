from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.services.ocupacion_service import OcupacionService
from app.schemas.schemas import (
    OcupacionCancelarRequest, OcupacionCreate, OcupacionFinalizarRequest,
    OcupacionResponse, EspacioDisponibleResponse, DisponibilidadQuery
)

router = APIRouter(prefix="/ocupaciones", tags=["Ocupaciones"])


@router.get("/", response_model=list[OcupacionResponse])
def listar_ocupaciones(
    solo_activas: bool = Query(False),
    patente: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return OcupacionService(db).listar(solo_activas=solo_activas, patente=patente)


@router.get("/{ocupacion_id}", response_model=OcupacionResponse)
def obtener_ocupacion(ocupacion_id: int, db: Session = Depends(get_db)):
    return OcupacionService(db).obtener(ocupacion_id)


@router.post("/", response_model=OcupacionResponse, status_code=status.HTTP_201_CREATED)
def registrar_ocupacion(data: OcupacionCreate, db: Session = Depends(get_db)):
    return OcupacionService(db).registrar(data)


@router.patch("/{ocupacion_id}/finalizar", response_model=OcupacionResponse)
def finalizar_ocupacion(
    ocupacion_id: int,
    body: OcupacionFinalizarRequest = OcupacionFinalizarRequest(),
    db: Session = Depends(get_db)
):
    return OcupacionService(db).finalizar(ocupacion_id, body)


@router.patch("/{ocupacion_id}/cancelar", response_model=OcupacionResponse)
def cancelar_ocupacion(
    ocupacion_id: int,
    body: OcupacionCancelarRequest = OcupacionCancelarRequest(),
    db: Session = Depends(get_db)
):
    return OcupacionService(db).cancelar(ocupacion_id, body)


# ── Disponibilidad ─────────────────────────────────────────
router_disponibilidad = APIRouter(prefix="/disponibilidad", tags=["Disponibilidad"])


@router_disponibilidad.get("/", response_model=list[EspacioDisponibleResponse])
def espacios_disponibles(
    desde: datetime = Query(..., description="Inicio del rango (ISO 8601)"),
    hasta: datetime = Query(..., description="Fin del rango (ISO 8601)"),
    calle_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = DisponibilidadQuery(desde=desde, hasta=hasta, calle_id=calle_id)
    return OcupacionService(db).espacios_disponibles(query)
