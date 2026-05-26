from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.ocupacion_repository import OcupacionRepository
from app.repositories.espacio_repository import EspacioRepository
from app.repositories.calle_repository import CalleRepository
from app.services.vehiculo_service import VehiculoService
from app.schemas.schemas import (
    EstadoOcupacion,
    OcupacionCancelarRequest,
    OcupacionCreate,
    OcupacionFinalizarRequest,
    DisponibilidadQuery,
    UnidadTiempo,
    TipoVehiculo,
)
from app.models.models import Ocupacion, Espacio
from app.config import settings
from app.services.tarifa_service import calcular_costo


# Factores de conversión a horas
CONVERSION_A_HORAS = {
    UnidadTiempo.horas: 1,
    UnidadTiempo.dias: 24,
}

# Límites máximos por unidad (leídos desde config)
def _get_limite(unidad: UnidadTiempo) -> int:
    limites = {
        UnidadTiempo.horas: settings.MAX_DURACION_HORAS,
        UnidadTiempo.dias: settings.MAX_DURACION_DIAS,
    }
    return limites[unidad]


class OcupacionService:

    def __init__(self, db: Session):
        self.repo = OcupacionRepository(db)
        self.espacio_repo = EspacioRepository(db)
        self.calle_repo = CalleRepository(db)
        self.vehiculo_service = VehiculoService(db)

    def _sincronizar_estados(self) -> None:
        self.repo.activar_programadas_vencidas(datetime.now())

    def listar(self, solo_activas: bool = False, patente: str | None = None) -> list[Ocupacion]:
        self._sincronizar_estados()
        if patente:
            return self.repo.get_por_patente(patente)
        return self.repo.get_all(solo_activas=solo_activas)

    def obtener(self, ocupacion_id: int) -> Ocupacion:
        self._sincronizar_estados()
        ocupacion = self.repo.get_by_id(ocupacion_id)
        if not ocupacion:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ocupación no encontrada")
        return ocupacion

    def registrar(self, data: OcupacionCreate) -> Ocupacion:
        self._sincronizar_estados()
        espacio = self.espacio_repo.get_by_id(data.espacio_id)
        if not espacio:
            raise HTTPException(status_code=404, detail="Espacio no encontrado")

        if not espacio.activo:
            raise HTTPException(
                status_code=409,
                detail="El espacio está desactivado y no puede ser ocupado"
            )

        if not espacio.calle.activo:
            raise HTTPException(
                status_code=409,
                detail="La calle del espacio está desactivada y no permite nuevas ocupaciones"
            )

        vehiculo = self.vehiculo_service.obtener_por_patente(data.patente)
        if not vehiculo.activo:
            raise HTTPException(
                status_code=409,
                detail="El vehículo está desactivado y no puede registrar nuevas ocupaciones"
            )

        # Validar límite según unidad de tiempo elegida
        unidad = data.unidad_tiempo
        limite = _get_limite(unidad)
        if data.duracion > limite:
            raise HTTPException(
                status_code=422,
                detail=f"La duración máxima en {unidad.value} es {limite} {unidad.value}"
            )

        # Convertir duración a horas para uso interno
        factor = CONVERSION_A_HORAS[unidad]
        duracion_horas = data.duracion * factor

        # Hora local normal
        ahora = datetime.now()
        inicio = data.inicio

        if inicio < ahora - timedelta(minutes=1):
            raise HTTPException(
                status_code=422,
                detail="La fecha de inicio no puede ser en el pasado"
            )

        fin_previsto = inicio + timedelta(hours=duracion_horas)

        if self.repo.hay_solapamiento(data.espacio_id, inicio, fin_previsto):
            raise HTTPException(
                status_code=409,
                detail="El espacio ya tiene una ocupación en ese intervalo de tiempo"
            )

        if self.repo.hay_solapamiento_por_vehiculo(vehiculo.id, inicio, fin_previsto):
            raise HTTPException(
                status_code=409,
                detail="El vehículo ya tiene una ocupación activa o programada en ese intervalo de tiempo"
            )

        # Inyectar duracion_minutos calculada antes de persistir
        data_dict = data.model_dump()
        data_dict["vehiculo_id"] = vehiculo.id
        data_dict["patente"] = vehiculo.patente
        data_dict["duracion_horas"] = duracion_horas
        data_dict["unidad_tiempo"] = unidad.value
        data_dict["estado"] = (
            EstadoOcupacion.programada.value
            if inicio > ahora
            else EstadoOcupacion.activa.value
        )
        data_dict["tipo_vehiculo"] = data.tipo_vehiculo.value
        data_dict["costo_previsto"] = calcular_costo(data.tipo_vehiculo.value, duracion_horas * 60)

        return self.repo.create_from_dict(data_dict)



    def finalizar(self, ocupacion_id: int, body: OcupacionFinalizarRequest) -> Ocupacion:
        ocupacion = self.obtener(ocupacion_id)

        if ocupacion.estado == EstadoOcupacion.cancelada.value:
            raise HTTPException(
                status_code=409,
                detail="La ocupación fue cancelada y no puede finalizarse"
            )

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

        duracion_real_min = int((fin - ocupacion.inicio).total_seconds() / 60)
        costo_calculado = calcular_costo(
            ocupacion.tipo_vehiculo or "AUTO", duracion_real_min
        )

        return self.repo.finalizar(ocupacion, fin, costo_calculado)

    def cancelar(self, ocupacion_id: int, body: OcupacionCancelarRequest) -> Ocupacion:
        ocupacion = self.obtener(ocupacion_id)

        if ocupacion.estado == EstadoOcupacion.finalizada.value:
            raise HTTPException(
                status_code=409,
                detail="No se puede cancelar una ocupación finalizada"
            )

        if ocupacion.estado == EstadoOcupacion.cancelada.value:
            raise HTTPException(
                status_code=409,
                detail="La ocupación ya fue cancelada"
            )

        fin_cancelacion = None
        if ocupacion.estado == EstadoOcupacion.activa.value:
            fin_cancelacion = body.fin_real or datetime.now()
            if fin_cancelacion <= ocupacion.inicio:
                raise HTTPException(
                    status_code=422,
                    detail="La fecha de cancelación debe ser posterior al inicio"
                )

        return self.repo.cancelar(ocupacion, fin_cancelacion)

    def espacios_disponibles(self, query: DisponibilidadQuery) -> list[Espacio]:
        self._sincronizar_estados()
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

        if query.calle_id is not None:
            calle = self.calle_repo.get_by_id(query.calle_id)
            if not calle:
                raise HTTPException(
                    status_code=404,
                    detail="Calle no encontrada"
                )
            if not calle.activo:
                raise HTTPException(
                    status_code=409,
                    detail="La calle está desactivada"
                )
            q = q.filter(Espacio.calle_id == query.calle_id)
        else:
            q = q.join(Espacio.calle).filter(Espacio.calle.has(activo=True))

        return q.all()
