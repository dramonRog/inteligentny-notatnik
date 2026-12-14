"""Wczytywanie konfiguracji aplikacji z pliku INI (poza kodem źródłowym)."""

from __future__ import annotations

import configparser
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config.ini"
DEFAULT_DB_FILENAME = "notatnik.db"


class ConfigError(Exception):
    """Plik konfiguracyjny jest uszkodzony lub zawiera niepoprawne wartości."""


@dataclass(frozen=True)
class AppConfig:
    db_path: Path


def load_config(config_path: Path | None = None) -> AppConfig:
    """Wczytuje konfigurację; brak pliku oznacza użycie wartości domyślnych."""
    path = config_path if config_path is not None else DEFAULT_CONFIG_PATH
    parser = _read_parser(path)
    return AppConfig(db_path=_resolve_db_path(parser, base_dir=path.parent))


def _read_parser(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    if not path.is_file():
        return parser
    try:
        parser.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError) as error:
        raise ConfigError(f"Nie można odczytać pliku konfiguracyjnego {path}: {error}") from error
    return parser


def _resolve_db_path(parser: configparser.ConfigParser, base_dir: Path) -> Path:
    raw_value = parser.get("database", "path", fallback=DEFAULT_DB_FILENAME).strip()
    if not raw_value:
        raise ConfigError("Ustawienie [database] path nie może być puste.")
    db_path = Path(raw_value).expanduser()
    if not db_path.is_absolute():
        db_path = base_dir / db_path
    return db_path
