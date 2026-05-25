from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.ocupacion_repository import OcupacionRepository
from app.repositories.espacio_repository import EspacioRepository
from app.schemas.schemas import OcupacionCreate, OcupacionFinalizarRequest, DisponibilidadQuery, UnidadTiempo
from app.models.models import Ocupacion, Espacio
from app.config import settings


# Factores de conversión a minutos
CONVERSION_A_MINUTOS = {
    UnidadTiempo.minutos: 1,
    UnidadTiempo.horas: 60,
    UnidadTiempo.dias: 1440,
}

# Límites máximos por unidad (leídos desde config)
def _get_limite(unidad: UnidadTiempo) -> int:
    limites = {
        UnidadTiempo.minutos: settings.MAX_DURACION_MINUTOS,
        UnidadTiempo.horas: settings.MAX_DURACION_HORAS,
        UnidadTiempo.dias: settings.MAX_DURACION_DIAS,
    }
    return limites[unidad]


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

        # Validar límite según unidad de tiempo elegida
        unidad = data.unidad_tiempo
        limite = _get_limite(unidad)
        if data.duracion > limite:
            raise HTTPException(
                status_code=422,
                detail=f"La duración máxima en {unidad.value} es {limite} {unidad.value}"
            )

        # Convertir duración a minutos para uso interno
        factor = CONVERSION_A_MINUTOS[unidad]
        duracion_minutos = data.duracion * factor

        # Hora local normal
        ahora = datetime.now()
        inicio = data.inicio

        if inicio < ahora - timedelta(minutes=1):
            raise HTTPException(
                status_code=422,
                detail="La fecha de inicio no puede ser en el pasado"
            )

        fin_previsto = inicio + timedelta(minutes=duracion_minutos)

        if self.repo.hay_solapamiento(data.espacio_id, inicio, fin_previsto):
            raise HTTPException(
                status_code=409,
                detail="El espacio ya tiene una ocupación en ese intervalo de tiempo"
            )

        # Inyectar duracion_minutos calculada antes de persistir
        data_dict = data.model_dump()
        data_dict["duracion_minutos"] = duracion_minutos
        data_dict["unidad_tiempo"] = unidad.value

        return self.repo.create_from_dict(data_dict)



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
