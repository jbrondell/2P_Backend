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
    ├── vehiculos.py
    └── ocupaciones.py   # incluye también /disponibilidad
```

---

## Configuración paso a paso

### 1. Base de datos PostgreSQL

Crear la base de datos:
```sql
CREATE DATABASE estacionamiento;
```

### 2. Variables de entorno

> **Formato de DATABASE_URL:** `postgresql://<usuario>:<password>@<host>:<puerto>/<nombre_db>`

### 3. Entorno virtual e instalación de dependencias

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 4. Migraciones con Alembic

Antes de ejecutar las migraciones, asegurate de configurar el parámetro `sqlalchemy.url` en el archivo `alembic.ini` (ubicado en la raíz del proyecto) con tu cadena de conexión a la base de datos:

```ini
sqlalchemy.url = postgresql://rubenpg:rubenpg@localhost:5432/estacionamiento
```

Luego, aplicar todas las migraciones para crear/actualizar las tablas:
```bash
alembic upgrade head
```

Para generar una nueva migración después de modificar modelos:
```bash
alembic revision --autogenerate -m "descripcion_del_cambio"
alembic upgrade head
```

> **Nota:** Si la base de datos ya está creada manualmente (sin migraciones previas), alinear el estado con: `alembic stamp head`

### 5. Levantar el servidor

```bash
uvicorn main:app --reload --port 8000
```

- API: `http://localhost:8000`
- Documentación Swagger: `http://localhost:8000/docs`
- Documentación ReDoc: `http://localhost:8000/redoc`

---

## Configuración de límites de tiempo

Los límites máximos por unidad se configuran en `.env` o en `app/config.py`:

| Variable | Defecto | Descripción |
|---|---|---|
| `MAX_DURACION_MINUTOS` | `60` | Máximo de minutos por ocupación |
| `MAX_DURACION_HORAS` | `24` | Máximo de horas por ocupación |
| `MAX_DURACION_DIAS` | `30` | Máximo de días por ocupación |

---

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Health check |
| GET | `/calles/` | Listar calles |
| POST | `/calles/` | Crear calle |
| PUT | `/calles/{id}` | Actualizar calle |
| PATCH | `/calles/{id}/desactivar` | Desactivar calle |
| DELETE | `/calles/{id}` | Eliminar calle |
| GET | `/espacios/` | Listar espacios (`?calle_id=`) |
| POST | `/espacios/` | Crear espacio |
| PUT | `/espacios/{id}` | Actualizar espacio |
| PATCH | `/espacios/{id}/desactivar` | Desactivar espacio |
| DELETE | `/espacios/{id}` | Eliminar espacio |
| GET | `/vehiculos/` | Listar vehículos (`?solo_activos=true`, `?patente=ABC123`) |
| POST | `/vehiculos/` | Crear vehículo |
| PUT | `/vehiculos/{id}` | Actualizar vehículo |
| PATCH | `/vehiculos/{id}/desactivar` | Desactivar vehículo |
| DELETE | `/vehiculos/{id}` | Eliminar vehículo |
| GET | `/ocupaciones/` | Listar (`?solo_activas=true`, `?patente=ABC123`) |
| POST | `/ocupaciones/` | Registrar ocupación |
| GET | `/ocupaciones/{id}` | Obtener ocupación |
| PATCH | `/ocupaciones/{id}/finalizar` | Finalizar ocupación |
| PATCH | `/ocupaciones/{id}/cancelar` | Cancelar ocupación |
| GET | `/disponibilidad/` | Espacios libres (`?desde=...&hasta=...&calle_id=`) |

### Ejemplo: registrar ocupación

```json
POST /ocupaciones/
{
  "espacio_id": 1,
  "patente": "ABC123",
  "inicio": "2026-05-25T18:00:00",
  "duracion": 30,
  "unidad_tiempo": "minutos"
}
```

`unidad_tiempo` acepta: `"minutos"`, `"horas"`, `"dias"`.  
Si se omite, el valor por defecto es `"minutos"`.

---

## Reglas de negocio

- Número de espacio **único por calle**.
- No se puede ocupar un espacio **inactivo**.
- No se puede ocupar un espacio cuya calle esté **inactiva**.
- No se puede registrar una ocupación para un vehículo **inactivo**.
- La duración no puede superar el límite configurado para la unidad elegida.
- No se permite **inicio en el pasado** (tolerancia de 1 minuto).
- No se permiten **solapamientos** de ocupaciones activas en el mismo espacio.
- No se permiten **solapamientos** de ocupaciones activas o programadas del mismo vehículo.
- Las ocupaciones manejan estados `PROGRAMADA`, `ACTIVA`, `FINALIZADA` y `CANCELADA`.
- Una ocupación cancelada no bloquea disponibilidad.
- No se puede cancelar una ocupación finalizada ni finalizar una ocupación cancelada.
- No se puede eliminar una calle con espacios, ni un espacio con ocupaciones activas.
- No se puede eliminar un vehículo con historial de ocupaciones.
- La finalización requiere que `fin_real > inicio`.
- La consulta de disponibilidad requiere que `hasta > desde`.
