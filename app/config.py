from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://rubenpg:rubenpg@localhost:5432/estacionamiento"

    # Límites por unidad de tiempo
    MAX_DURACION_HORAS: int = 24      # máximo 24 horas
    MAX_DURACION_DIAS: int = 30       # máximo 30 días

    # Tarifas por hora (en guaraníes)
    TARIFA_AUTO_GS_HORA: int = 3000
    TARIFA_MOTO_GS_HORA: int = 1000

    class Config:
        env_file = ".env"


settings = Settings()

