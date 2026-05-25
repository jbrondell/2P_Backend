from pydantic import BaseModel, Field, field_validator, field_serializer
from datetime import datetime
from typing import Optional
from enum import Enum


class UnidadTiempo(str, Enum):
    minutos = "minutos"
    horas = "horas"
    dias = "dias"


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


# ── Ocupacion ─────────────────────────────────────────────
class OcupacionCreate(BaseModel):
    espacio_id: int
    patente: str = Field(..., min_length=1, max_length=20)
    inicio: datetime
    duracion: int = Field(..., gt=0, description="Valor de la duración (entero positivo)")
    unidad_tiempo: UnidadTiempo = Field(default=UnidadTiempo.minutos, description="Unidad de tiempo: minutos, horas o dias")

    @field_validator("patente")
    @classmethod
    def patente_upper(cls, v: str) -> str:
        return v.strip().upper()


class OcupacionFinalizarRequest(BaseModel):
    fin_real: Optional[datetime] = None  # si no se envía, se usa la hora actual


class OcupacionResponse(BaseModel):
    id: int
    espacio_id: int
    patente: str
    inicio: datetime
    duracion_minutos: int
    unidad_tiempo: Optional[str] = None
    fin_real: Optional[datetime]
    activa: bool
    creado_en: datetime
    espacio: EspacioResponse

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
