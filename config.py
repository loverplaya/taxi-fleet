import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class ConfigError(Exception):
    """Ошибка в настройках"""


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    admin_password: str


def load_settings() -> Settings:
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    if not admin_password:
        raise ConfigError(
            "Не задан пароль администратора.\n"
            "Создайте файл .env (образец — .env.example) и укажите ADMIN_PASSWORD."
        )

    try:
        db_port = int(os.getenv("DB_PORT", "5432"))
    except ValueError:
        raise ConfigError("Параметр DB_PORT в файле .env должен быть числом.") from None

    return Settings(
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=db_port,
        db_name=os.getenv("DB_NAME", "taxipark"),
        db_user=os.getenv("DB_USER", "postgres"),
        db_password=os.getenv("DB_PASSWORD", ""),
        admin_password=admin_password,
    )