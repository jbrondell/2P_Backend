from pydantic import BaseModel, Field, field_validator, field_serializer
from datetime import datetime
from typing import Optional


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
    duracion_minutos: int = Field(..., gt=0, le=1440)  # máximo 24hs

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
