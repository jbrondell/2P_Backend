import math
from app.config import settings


def calcular_costo(tipo_vehiculo: str, duracion_minutos: int) -> int:
    """
    Calcula el costo de estacionamiento en guaraníes.

    Reglas:
    - BICI_DELIVERY: siempre 0 (exonerado)
    - AUTO: Gs. 3.000 por hora (fraccionado al alza cada 60 min)
    - MOTO: Gs. 1.000 por hora (fraccionado al alza cada 60 min)
    """
    if tipo_vehiculo == "BICI_DELIVERY":
        return 0

    tarifas = {
        "AUTO": settings.TARIFA_AUTO_GS_HORA,
        "MOTO": settings.TARIFA_MOTO_GS_HORA,
    }

    gs_hora = tarifas.get(tipo_vehiculo, 0)
    if gs_hora == 0 or duracion_minutos <= 0:
        return 0

    horas = math.ceil(duracion_minutos / 60)
    return horas * gs_hora
