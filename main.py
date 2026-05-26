from fastapi import FastAPI
from app.database import engine, Base
from app.routers.calles import router as calles_router
from app.routers.espacios import router as espacios_router
from app.routers.vehiculos import router as vehiculos_router
from app.routers.ocupaciones import router as ocupaciones_router, router_disponibilidad

# Crea las tablas si no existen (para desarrollo)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Estacionamiento Tarifado",
    description="API REST para la gestión de espacios de estacionamiento y ocupaciones.",
    version="1.0.0",
)

app.include_router(calles_router)
app.include_router(espacios_router)
app.include_router(vehiculos_router)
app.include_router(ocupaciones_router)
app.include_router(router_disponibilidad)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Sistema de Estacionamiento funcionando"}
