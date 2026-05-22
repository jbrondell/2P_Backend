# Sistema de Estacionamiento Tarifado
Backend desarrollado con **Python + FastAPI + SQLAlchemy + PostgreSQL**.

## Arquitectura

```
app/
├── main.py              # Entrypoint FastAPI
├── config.py            # Configuración (variables de entorno)
├── database.py          # Engine, sesión y Base declarativa
├── models/
│   └── models.py        # Modelos SQLAlchemy (Calle, Espacio, Ocupacion)
├── schemas/
│   └── schemas.py       # Schemas Pydantic (request/response)
├── repositories/
│   ├── calle_repository.py
│   ├── espacio_repository.py
│   └── ocupacion_repository.py
├── services/
│   ├── calle_service.py
│   ├── espacio_service.py
│   └── ocupacion_service.py
└── routers/
    ├── calles.py
    ├── espacios.py
    └── ocupaciones.py   # incluye también /disponibilidad
```

## Configuración

1. Crear base de datos PostgreSQL:
```sql
CREATE DATABASE estacionamiento;
```

2. Copiar `.env.example` a `.env` y ajustar la URL:
```
DATABASE_URL=postgresql://usuario:password@localhost:5432/estacionamiento
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar:
```bash
uvicorn app.main:app --reload
```

La API estará disponible en `http://localhost:8000`
Documentación Swagger: `http://localhost:8000/docs`

## Endpoints principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | /calles | Listar calles |
| POST | /calles | Crear calle |
| PUT | /calles/{id} | Actualizar calle |
| DELETE | /calles/{id} | Eliminar calle |
| GET | /espacios | Listar espacios (filtrar por `?calle_id=`) |
| POST | /espacios | Crear espacio |
| PUT | /espacios/{id} | Actualizar espacio |
| PATCH | /espacios/{id}/desactivar | Desactivar espacio |
| DELETE | /espacios/{id} | Eliminar espacio |
| GET | /ocupaciones | Listar ocupaciones (`?solo_activas=true`, `?patente=ABC123`) |
| POST | /ocupaciones | Registrar ocupación |
| PATCH | /ocupaciones/{id}/finalizar | Finalizar ocupación |
| GET | /disponibilidad | Espacios disponibles (`?desde=...&hasta=...&calle_id=`) |

## Reglas de negocio implementadas

- Un espacio tiene número **único por calle**.
- No se puede ocupar un espacio **inactivo**.
- No se puede registrar una ocupación con **inicio en el pasado** (tolerancia 5 min).
- No se permiten **solapamientos** de ocupaciones en el mismo espacio.
- No se puede eliminar una calle con espacios, ni un espacio con ocupaciones activas.
- La finalización valida que `fin_real > inicio`.
- La consulta de disponibilidad valida que `hasta > desde`.
