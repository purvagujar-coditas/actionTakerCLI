"""Settings: flag > environment variable > config file in the data folder > default."""

import json
import math
import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

EXIT_INVALID_CONFIG = 2

DEFAULT_DATA_DIR = "data"
DEFAULT_STORAGE_BACKEND = "local"
DEFAULT_FUZZY_THRESHOLD = 0.85
DEFAULT_MAIL_BACKEND = "gmail"
CONFIG_FILE_NAME = "config.json"
PEOPLE_FILE_NAME = "people"

STORAGE_BACKENDS = frozenset({"local"})
MAIL_BACKENDS = frozenset({"gmail", "fake"})

ENV_PREFIX = "ACTIONTRACK_"
# Settings that may appear in the config file. `data_dir` may not: the file lives inside it.
FILE_SETTINGS = ("storage_backend", "people_directory", "today", "fuzzy_threshold", "mail_backend")
ALL_SETTINGS = ("data_dir", *FILE_SETTINGS)

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class ConfigError(Exception):
    """An invalid setting. The CLI prints `message` and exits with `exit_code`."""

    exit_code = EXIT_INVALID_CONFIG

    def __init__(self, setting: str, message: str) -> None:
        super().__init__(message)
        self.setting = setting
        self.message = message


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    storage_backend: str
    people_directory: Path
    today: date
    fuzzy_threshold: float
    mail_backend: str


def env_name(setting: str) -> str:
    return ENV_PREFIX + setting.upper()


def _absolute(path: str | Path, cwd: Path) -> Path:
    return Path(os.path.abspath(cwd / path))


def _fail(setting: str, value: object, origin: str, why: str) -> ConfigError:
    return ConfigError(setting, f"invalid {setting} {value!r} ({origin}): {why}")


def _parse_path(setting: str, value: Any, origin: str, cwd: Path) -> Path:
    if not isinstance(value, str | Path) or not str(value).strip():
        raise _fail(setting, value, origin, "expected a path")
    return _absolute(str(value).strip(), cwd)


def _parse_choice(allowed: frozenset[str]) -> Callable[[str, Any, str, Path], str]:
    def parse(setting: str, value: Any, origin: str, cwd: Path) -> str:
        if not isinstance(value, str) or value.strip().lower() not in allowed:
            raise _fail(setting, value, origin, f"unknown backend; choose one of {sorted(allowed)}")
        return value.strip().lower()

    return parse


def _parse_today(setting: str, value: Any, origin: str, cwd: Path) -> date:
    if isinstance(value, date):
        return value
    if not isinstance(value, str) or not _ISO_DATE.fullmatch(value.strip()):
        raise _fail(setting, value, origin, "expected a date as YYYY-MM-DD")
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise _fail(setting, value, origin, "not a real calendar date") from None


def _parse_threshold(setting: str, value: Any, origin: str, cwd: Path) -> float:
    if isinstance(value, bool):
        raise _fail(setting, value, origin, "expected a number between 0 and 1")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise _fail(setting, value, origin, "expected a number between 0 and 1") from None
    if math.isnan(number) or not 0.0 <= number <= 1.0:
        raise _fail(setting, value, origin, "must be between 0 and 1")
    return number


_PARSERS: dict[str, Callable[[str, Any, str, Path], Any]] = {
    "data_dir": _parse_path,
    "storage_backend": _parse_choice(STORAGE_BACKENDS),
    "people_directory": _parse_path,
    "today": _parse_today,
    "fuzzy_threshold": _parse_threshold,
    "mail_backend": _parse_choice(MAIL_BACKENDS),
}


def _read_config_file(data_dir: Path) -> dict[str, Any]:
    path = data_dir / CONFIG_FILE_NAME
    if not path.exists():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ConfigError("config file", f"cannot read config file {path}: {exc}") from None
    if not isinstance(loaded, dict):
        raise ConfigError("config file", f"config file {path} must contain a JSON object")
    for key in loaded:
        if key == "data_dir":
            raise ConfigError("data_dir", f"data_dir cannot be set in config file {path}")
        if key not in FILE_SETTINGS:
            raise ConfigError(str(key), f"unknown setting {key!r} in config file {path}")
    return loaded


def load_settings(
    flags: Mapping[str, Any] | None = None,
    env: Mapping[str, str] | None = None,
    *,
    cwd: Path | None = None,
    default_today: Callable[[], date] = date.today,
) -> Settings:
    """Build Settings. Raises ConfigError (exit code 2) naming the offending setting.

    `flags` maps setting names to values (None means not given). `env` defaults to os.environ.
    Relative paths resolve against `cwd`. `default_today` supplies "today" when nothing sets
    it; it is a parameter so tests never touch the real clock. `data_dir` comes from flag,
    env or default only, because the config file lives inside it.
    """
    flags = flags or {}
    env = os.environ if env is None else env
    cwd = Path.cwd() if cwd is None else cwd

    unknown = set(flags) - set(ALL_SETTINGS)
    if unknown:
        raise ConfigError(sorted(unknown)[0], f"unknown setting {sorted(unknown)[0]!r}")

    def pick(name: str, file_values: Mapping[str, Any]) -> tuple[Any, str] | None:
        if flags.get(name) is not None:
            return flags[name], f"flag --{name.replace('_', '-')}"
        if env.get(env_name(name)) not in (None, ""):
            return env[env_name(name)], f"environment variable {env_name(name)}"
        if name in file_values:
            return file_values[name], f"config file {CONFIG_FILE_NAME}"
        return None

    def resolve(name: str, file_values: Mapping[str, Any], default: Any) -> Any:
        found = pick(name, file_values)
        value, origin = found if found else (default, "default")
        return _PARSERS[name](name, value, origin, cwd)

    data_dir = resolve("data_dir", {}, DEFAULT_DATA_DIR)
    file_values = _read_config_file(data_dir)

    storage_backend = resolve("storage_backend", file_values, DEFAULT_STORAGE_BACKEND)
    people_directory = resolve("people_directory", file_values, data_dir / PEOPLE_FILE_NAME)
    fuzzy_threshold = resolve("fuzzy_threshold", file_values, DEFAULT_FUZZY_THRESHOLD)
    mail_backend = resolve("mail_backend", file_values, DEFAULT_MAIL_BACKEND)
    today = resolve("today", file_values, None) if pick("today", file_values) else default_today()

    return Settings(
        data_dir=data_dir,
        storage_backend=storage_backend,
        people_directory=people_directory,
        today=today,
        fuzzy_threshold=fuzzy_threshold,
        mail_backend=mail_backend,
    )
