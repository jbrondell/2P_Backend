from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.ocupacion_repository import OcupacionRepository
from app.repositories.espacio_repository import EspacioRepository
from app.schemas.schemas import OcupacionCreate, OcupacionFinalizarRequest, DisponibilidadQuery
from app.models.models import Ocupacion, Espacio


class OcupacionService:

    def __init__(self, db: Session):
        self.repo = OcupacionRepository(db)
        self.espacio_repo = EspacioRepository(db)

    def listar(self, solo_activas: bool = False, patente: str | None = None) -> list[Ocupacion]:
        if patente:
            return self.repo.get_por_patente(patente)
        return self.repo.get_all(solo_activas=solo_activas)

    def obtener(self, ocupacion_id: int) -> Ocupacion:
        ocupacion = self.repo.get_by_id(ocupacion_id)
        if not ocupacion:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ocupación no encontrada")
        return ocupacion

    def registrar(self, data: OcupacionCreate) -> Ocupacion:
        espacio = self.espacio_repo.get_by_id(data.espacio_id)
        if not espacio:
            raise HTTPException(status_code=404, detail="Espacio no encontrado")

        if not espacio.activo:
            raise HTTPException(
                status_code=409,
                detail="El espacio está desactivado y no puede ser ocupado"
            )

        # Hora local normal
        ahora = datetime.now()
        inicio = data.inicio

        if inicio < ahora - timedelta(minutes=1):
            raise HTTPException(
                status_code=422,
                detail="La fecha de inicio no puede ser en el pasado"
            )

        fin_previsto = inicio + timedelta(minutes=data.duracion_minutos)

        if self.repo.hay_solapamiento(data.espacio_id, inicio, fin_previsto):
            raise HTTPException(
                status_code=409,
                detail="El espacio ya tiene una ocupación en ese intervalo de tiempo"
            )

        return self.repo.create(data)

    def finalizar(self, ocupacion_id: int, body: OcupacionFinalizarRequest) -> Ocupacion:
        ocupacion = self.obtener(ocupacion_id)

        if not ocupacion.activa:
            raise HTTPException(
                status_code=409,
                detail="La ocupación ya fue finalizada"
            )

        # si no vino fin_real, usar ahora
        fin = body.fin_real or datetime.now()

        if fin <= ocupacion.inicio:
            raise HTTPException(
                status_code=422,
                detail="La fecha de fin debe ser posterior al inicio"
            )

        return self.repo.finalizar(ocupacion, fin)

    def espacios_disponibles(self, query: DisponibilidadQuery) -> list[Espacio]:
        desde = query.desde
        hasta = query.hasta

        if hasta <= desde:
            raise HTTPException(
                status_code=422,
                detail="'hasta' debe ser posterior a 'desde'"
            )

        ids_ocupados = self.repo.get_espacios_ocupados_en_rango(desde, hasta)

        q = self.espacio_repo.db.query(Espacio).filter(
            Espacio.activo == True,
            ~Espacio.id.in_(ids_ocupados)
        )

        if query.calle_id:
            q = q.filter(Espacio.calle_id == query.calle_id)

        return q.all()
