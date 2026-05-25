from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://rubenpg:rubenpg@localhost:5432/estacionamiento"

    # Límites por unidad de tiempo
    MAX_DURACION_MINUTOS: int = 60    # máximo 60 minutos
    MAX_DURACION_HORAS: int = 24      # máximo 24 horas
    MAX_DURACION_DIAS: int = 30       # máximo 30 días

    class Config:
        env_file = ".env"


settings = Settings()

