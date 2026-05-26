from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from datetime import datetime
from app.models.models import Ocupacion
from app.schemas.schemas import OcupacionCreate
from typing import Optional


class OcupacionRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, solo_activas: bool = False) -> list[Ocupacion]:
        query = self.db.query(Ocupacion)
        if solo_activas:
            query = query.filter(Ocupacion.activa == True)
        return query.order_by(Ocupacion.inicio.desc()).all()

    def get_by_id(self, ocupacion_id: int) -> Optional[Ocupacion]:
        return self.db.query(Ocupacion).filter(Ocupacion.id == ocupacion_id).first()

    def get_activa_por_espacio(self, espacio_id: int) -> Optional[Ocupacion]:
        return (
            self.db.query(Ocupacion)
            .filter(Ocupacion.espacio_id == espacio_id, Ocupacion.activa == True)
            .first()
        )

    def get_por_patente(self, patente: str) -> list[Ocupacion]:
        return (
            self.db.query(Ocupacion)
            .filter(Ocupacion.patente == patente.upper())
            .order_by(Ocupacion.inicio.desc())
            .all()
        )

    def activar_programadas_vencidas(self, ahora: datetime) -> None:
        ocupaciones = (
            self.db.query(Ocupacion)
            .filter(
                Ocupacion.estado == "PROGRAMADA",
                Ocupacion.activa == True,
                Ocupacion.inicio <= ahora,
            )
            .all()
        )

        if not ocupaciones:
            return

        for ocupacion in ocupaciones:
            ocupacion.estado = "ACTIVA"
        self.db.commit()

    from sqlalchemy import and_, or_, func

    def hay_solapamiento(self, espacio_id: int, inicio: datetime, fin: datetime, excluir_id: Optional[int] = None) -> bool:
        fin_ocupacion = Ocupacion.inicio + func.make_interval(
            0, 0, 0, 0, Ocupacion.duracion_horas, 0
        )

        query = self.db.query(Ocupacion).filter(
            Ocupacion.espacio_id == espacio_id,
            Ocupacion.activa == True,
            or_(
                and_(Ocupacion.inicio <= inicio, inicio < fin_ocupacion),
                and_(inicio <= Ocupacion.inicio, Ocupacion.inicio < fin),
            )
        )

        if excluir_id:
            query = query.filter(Ocupacion.id != excluir_id)

        return query.first() is not None

    def hay_solapamiento_por_vehiculo(self, vehiculo_id: int, inicio: datetime, fin: datetime, excluir_id: Optional[int] = None) -> bool:
        fin_ocupacion = Ocupacion.inicio + func.make_interval(
            0, 0, 0, 0, Ocupacion.duracion_horas, 0
        )

        query = self.db.query(Ocupacion).filter(
            Ocupacion.vehiculo_id == vehiculo_id,
            Ocupacion.activa == True,
            Ocupacion.inicio < fin,
            fin_ocupacion > inicio,
        )

        if excluir_id:
            query = query.filter(Ocupacion.id != excluir_id)

        return query.first() is not None

    def get_espacios_ocupados_en_rango(self, desde: datetime, hasta: datetime) -> list[int]:
        """Retorna IDs de espacios ocupados en el rango de tiempo dado."""
        from sqlalchemy import func, cast
        from sqlalchemy.dialects.postgresql import INTERVAL

        ocupaciones = (
            self.db.query(Ocupacion.espacio_id)
            .filter(
                Ocupacion.activa == True,
                Ocupacion.inicio < hasta,
                (Ocupacion.inicio + func.make_interval(0, 0, 0, 0, Ocupacion.duracion_horas, 0)) > desde,
            )
            .all()
        )
        return [o.espacio_id for o in ocupaciones]

    def create(self, data: OcupacionCreate) -> Ocupacion:
        ocupacion = Ocupacion(**data.model_dump())
        self.db.add(ocupacion)
        self.db.commit()
        self.db.refresh(ocupacion)
        return ocupacion

    def create_from_dict(self, data: dict) -> Ocupacion:
        """Crea una ocupación a partir de un dict con duracion_minutos ya calculado."""
        # Eliminar campos que no existen en el modelo
        campos_modelo = {c.name for c in Ocupacion.__table__.columns}
        data_filtrado = {k: v for k, v in data.items() if k in campos_modelo}
        ocupacion = Ocupacion(**data_filtrado)
        self.db.add(ocupacion)
        self.db.commit()
        self.db.refresh(ocupacion)
        return ocupacion


    def finalizar(self, ocupacion: Ocupacion, fin_real: Optional[datetime] = None, costo_calculado: Optional[int] = None) -> Ocupacion:
        ocupacion.fin_real = fin_real or datetime.now()
        ocupacion.estado = "FINALIZADA"
        ocupacion.activa = False
        if costo_calculado is not None:
            ocupacion.costo_calculado = costo_calculado
        self.db.commit()
        self.db.refresh(ocupacion)
        return ocupacion

    def cancelar(self, ocupacion: Ocupacion, fin_real: Optional[datetime] = None) -> Ocupacion:
        if fin_real is not None:
            ocupacion.fin_real = fin_real
        ocupacion.estado = "CANCELADA"
        ocupacion.activa = False
        self.db.commit()
        self.db.refresh(ocupacion)
        return ocupacion
