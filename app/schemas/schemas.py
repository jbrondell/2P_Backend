from pydantic import BaseModel, Field, field_validator, field_serializer
from datetime import datetime
from typing import Optional
from enum import Enum


class UnidadTiempo(str, Enum):
    horas = "horas"
    dias  = "dias"


class TipoVehiculo(str, Enum):
    auto          = "AUTO"
    moto          = "MOTO"
    bici_delivery = "BICI_DELIVERY"


class EstadoOcupacion(str, Enum):
    programada = "PROGRAMADA"
    activa = "ACTIVA"
    finalizada = "FINALIZADA"
    cancelada = "CANCELADA"


# ── Calle ────────────────────────────────────────────────
class CalleCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    descripcion: Optional[str] = None


class CalleUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    descripcion: Optional[str] = None
    activo: Optional[bool] = None


class CalleResponse(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str]
    activo: bool

    model_config = {"from_attributes": True}

# ── Espacio ───────────────────────────────────────────────
class EspacioCreate(BaseModel):
    numero: int = Field(..., gt=0)
    calle_id: int
    descripcion: Optional[str] = None


class EspacioUpdate(BaseModel):
    numero: Optional[int] = Field(None, gt=0)
    activo: Optional[bool] = None
    descripcion: Optional[str] = None


class EspacioResponse(BaseModel):
    id: int
    numero: int
    calle_id: int
    activo: bool
    descripcion: Optional[str]
    calle: CalleResponse

    model_config = {"from_attributes": True}


class EspacioDisponibleResponse(BaseModel):
    id: int
    numero: int
    calle: CalleResponse
    activo: bool

    model_config = {"from_attributes": True}


# ── Vehiculo ──────────────────────────────────────────────
class VehiculoCreate(BaseModel):
    patente: str = Field(..., min_length=1, max_length=20)
    marca: Optional[str] = Field(None, max_length=50)
    modelo: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=30)

    @field_validator("patente")
    @classmethod
    def patente_upper(cls, v: str) -> str:
        return v.strip().upper()


class VehiculoUpdate(BaseModel):
    patente: Optional[str] = Field(None, min_length=1, max_length=20)
    marca: Optional[str] = Field(None, max_length=50)
    modelo: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=30)
    activo: Optional[bool] = None

    @field_validator("patente")
    @classmethod
    def patente_upper(cls, v: Optional[str]) -> Optional[str]:
        return v.strip().upper() if v is not None else v


class VehiculoResponse(BaseModel):
    id: int
    patente: str
    marca: Optional[str]
    modelo: Optional[str]
    color: Optional[str]
    activo: bool
    creado_en: datetime

    @field_serializer("creado_en")
    def serialize_datetime(self, value):
        return value.strftime("%Y-%m-%d %H:%M:%S")

    model_config = {"from_attributes": True}


# ── Ocupacion ─────────────────────────────────────────────
class OcupacionCreate(BaseModel):
    espacio_id: int
    patente: str = Field(..., min_length=1, max_length=20)
    inicio: datetime
    duracion: int = Field(..., gt=0, description="Valor de la duración (entero positivo)")
    unidad_tiempo: UnidadTiempo = Field(default=UnidadTiempo.horas, description="Unidad de tiempo: horas o dias")
    tipo_vehiculo: TipoVehiculo = Field(..., description="Tipo de vehículo: AUTO, MOTO o BICI_DELIVERY")

    @field_validator("patente")
    @classmethod
    def patente_upper(cls, v: str) -> str:
        return v.strip().upper()


class OcupacionFinalizarRequest(BaseModel):
    fin_real: Optional[datetime] = None  # si no se envía, se usa la hora actual


class OcupacionCancelarRequest(BaseModel):
    fin_real: Optional[datetime] = None
    motivo: Optional[str] = Field(None, max_length=255)


class OcupacionResponse(BaseModel):
    id: int
    espacio_id: int
    vehiculo_id: Optional[int] = None
    patente: str
    inicio: datetime
    duracion_horas: int
    unidad_tiempo: Optional[str] = None
    fin_real: Optional[datetime]
    estado: EstadoOcupacion
    activa: bool
    creado_en: datetime
    espacio: EspacioResponse
    vehiculo: Optional[VehiculoResponse] = None
    tipo_vehiculo: Optional[str] = None
    costo_previsto: Optional[int] = None
    costo_calculado: Optional[int] = None

    @field_serializer("inicio", "fin_real", "creado_en")
    def serialize_datetime(self, value):
        if value is None:
            return None
        return value.strftime("%Y-%m-%d %H:%M:%S")

    model_config = {"from_attributes": True}


# ── Filtros de disponibilidad ─────────────────────────────
class DisponibilidadQuery(BaseModel):
    desde: datetime
    hasta: datetime
    calle_id: Optional[int] = None
