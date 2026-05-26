from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Calle(Base):
    __tablename__ = "calles"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True, nullable=True)

    espacios = relationship("Espacio", back_populates="calle", cascade="all, delete-orphan")


class Espacio(Base):
    __tablename__ = "espacios"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(Integer, nullable=False)
    calle_id = Column(Integer, ForeignKey("calles.id"), nullable=False)
    activo = Column(Boolean, default=True, nullable=False)
    descripcion = Column(String(255), nullable=True)

    __table_args__ = (
        UniqueConstraint("numero", "calle_id", name="uq_numero_calle"),
    )

    calle = relationship("Calle", back_populates="espacios")
    ocupaciones = relationship("Ocupacion", back_populates="espacio")


class Vehiculo(Base):
    __tablename__ = "vehiculos"

    id = Column(Integer, primary_key=True, index=True)
    patente = Column(String(20), nullable=False, unique=True, index=True)
    marca = Column(String(50), nullable=True)
    modelo = Column(String(50), nullable=True)
    color = Column(String(30), nullable=True)
    activo = Column(Boolean, default=True, nullable=False)
    creado_en = Column(DateTime, default=datetime.now)

    ocupaciones = relationship("Ocupacion", back_populates="vehiculo")


class Ocupacion(Base):
    __tablename__ = "ocupaciones"

    id = Column(Integer, primary_key=True, index=True)
    espacio_id = Column(Integer, ForeignKey("espacios.id"), nullable=False)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=True)
    patente = Column(String(20), nullable=False)
    inicio = Column(DateTime, nullable=False)
    duracion_horas = Column(Integer, nullable=False)  # duración prevista en horas
    unidad_tiempo = Column(String(10), nullable=True)   # unidad original: horas, dias
    fin_real = Column(DateTime, nullable=True)          # cuando se registra la salida
    estado = Column(String(20), default="ACTIVA", nullable=False)
    activa = Column(Boolean, default=True, nullable=False)
    creado_en = Column(DateTime, default=datetime.now)
    tipo_vehiculo = Column(String(20), nullable=True)   # AUTO, MOTO, BICI_DELIVERY
    costo_previsto = Column(Integer, nullable=True)     # estimado al crear (en Gs.)
    costo_calculado = Column(Integer, nullable=True)    # real al finalizar (en Gs.)

    espacio = relationship("Espacio", back_populates="ocupaciones")
    vehiculo = relationship("Vehiculo", back_populates="ocupaciones")


