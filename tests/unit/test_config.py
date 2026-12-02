import json
from datetime import date

import pytest

from actiontrack.config import ConfigError, load_settings

FAKE_TODAY = date(2026, 12, 2)


def load(tmp_path, flags=None, env=None, **kw):
    return load_settings(flags, env or {}, cwd=tmp_path, default_today=lambda: FAKE_TODAY, **kw)


def write_config(tmp_path, content, data="data"):
    d = tmp_path / data
    d.mkdir(exist_ok=True)
    (d / "config.json").write_text(
        content if isinstance(content, str) else json.dumps(content), encoding="utf-8"
    )


def test_defaults(tmp_path):
    s = load(tmp_path)
    assert s.data_dir == tmp_path / "data"
    assert s.storage_backend == "local"
    assert s.people_directory == tmp_path / "data" / "people"
    assert s.today == FAKE_TODAY
    assert s.fuzzy_threshold == 0.85
    assert s.mail_backend == "gmail"


def test_default_today_comes_from_injected_clock_only(tmp_path):
    calls = []
    load_settings({}, {}, cwd=tmp_path, default_today=lambda: calls.append(1) or FAKE_TODAY)
    assert calls == [1]
    # an explicit today never consults the clock
    load_settings({"today": "2026-01-01"}, {}, cwd=tmp_path, default_today=lambda: 1 / 0)


def test_precedence_flag_over_env_over_file_over_default(tmp_path):
    write_config(tmp_path, {"fuzzy_threshold": 0.5, "mail_backend": "fake"})
    assert load(tmp_path).fuzzy_threshold == 0.5
    env = {"ACTIONTRACK_FUZZY_THRESHOLD": "0.6"}
    assert load(tmp_path, env=env).fuzzy_threshold == 0.6
    assert load(tmp_path, {"fuzzy_threshold": 0.7}, env).fuzzy_threshold == 0.7
    # other file setting unaffected
    assert load(tmp_path, {"fuzzy_threshold": 0.7}, env).mail_backend == "fake"


def test_none_flag_and_empty_env_fall_through(tmp_path):
    write_config(tmp_path, {"mail_backend": "fake"})
    s = load(tmp_path, {"mail_backend": None}, {"ACTIONTRACK_MAIL_BACKEND": ""})
    assert s.mail_backend == "fake"


def test_data_dir_from_flag_and_env_and_config_read_from_it(tmp_path):
    write_config(tmp_path, {"mail_backend": "fake"}, data="elsewhere")
    s = load(tmp_path, env={"ACTIONTRACK_DATA_DIR": "elsewhere"})
    assert s.data_dir == tmp_path / "elsewhere"
    assert s.mail_backend == "fake"
    assert s.people_directory == tmp_path / "elsewhere" / "people"
    s = load(tmp_path, {"data_dir": "other"}, {"ACTIONTRACK_DATA_DIR": "elsewhere"})
    assert s.data_dir == tmp_path / "other"
    assert s.mail_backend == "gmail"  # no config file there


def test_paths_resolve_relative_to_cwd_and_absolute_kept(tmp_path):
    s = load(tmp_path, {"data_dir": "a/../b", "people_directory": str(tmp_path / "p.csv")})
    assert s.data_dir == tmp_path / "b"
    assert s.people_directory == tmp_path / "p.csv"
    assert (
        load(tmp_path, {"people_directory": "x/people"}).people_directory
        == tmp_path / "x" / "people"
    )


@pytest.mark.parametrize(
    ("flags", "setting"),
    [
        ({"today": "2026-13-01"}, "today"),
        ({"today": "2026-02-30"}, "today"),
        ({"today": "tomorrow"}, "today"),
        ({"today": "20260901"}, "today"),
        ({"fuzzy_threshold": 1.5}, "fuzzy_threshold"),
        ({"fuzzy_threshold": -0.1}, "fuzzy_threshold"),
        ({"fuzzy_threshold": "abc"}, "fuzzy_threshold"),
        ({"fuzzy_threshold": "nan"}, "fuzzy_threshold"),
        ({"fuzzy_threshold": True}, "fuzzy_threshold"),
        ({"storage_backend": "postgres"}, "storage_backend"),
        ({"mail_backend": "smtp"}, "mail_backend"),
        ({"data_dir": "  "}, "data_dir"),
        ({"bogus": 1}, "bogus"),
    ],
)
def test_invalid_flag_values_name_the_setting(tmp_path, flags, setting):
    with pytest.raises(ConfigError) as exc:
        load(tmp_path, flags)
    assert exc.value.setting == setting
    assert setting in exc.value.message
    assert exc.value.exit_code == 2


def test_threshold_bounds_are_inclusive(tmp_path):
    assert load(tmp_path, {"fuzzy_threshold": 0}).fuzzy_threshold == 0.0
    assert load(tmp_path, {"fuzzy_threshold": "1"}).fuzzy_threshold == 1.0


def test_error_names_origin_of_bad_value(tmp_path):
    with pytest.raises(ConfigError, match="environment variable ACTIONTRACK_TODAY"):
        load(tmp_path, env={"ACTIONTRACK_TODAY": "nope"})
    with pytest.raises(ConfigError, match="flag --fuzzy-threshold"):
        load(tmp_path, {"fuzzy_threshold": 9})
    write_config(tmp_path, {"mail_backend": "smtp"})
    with pytest.raises(ConfigError, match="config file config.json"):
        load(tmp_path)


def test_values_are_case_and_space_tolerant_for_backends(tmp_path):
    assert load(tmp_path, {"mail_backend": " FAKE "}).mail_backend == "fake"


def test_config_file_errors_include_path(tmp_path):
    write_config(tmp_path, "{not json")
    with pytest.raises(ConfigError) as exc:
        load(tmp_path)
    assert str(tmp_path / "data" / "config.json") in exc.value.message
    write_config(tmp_path, "[1, 2]")
    with pytest.raises(ConfigError, match="JSON object"):
        load(tmp_path)


def test_config_file_rejects_unknown_keys_and_data_dir(tmp_path):
    write_config(tmp_path, {"fuzzy_treshold": 0.5})
    with pytest.raises(ConfigError) as exc:
        load(tmp_path)
    assert exc.value.setting == "fuzzy_treshold"
    write_config(tmp_path, {"data_dir": "x"})
    with pytest.raises(ConfigError) as exc:
        load(tmp_path)
    assert exc.value.setting == "data_dir"


def test_config_file_today_and_json_number_threshold(tmp_path):
    write_config(tmp_path, {"today": "2026-12-02", "fuzzy_threshold": 1})
    s = load(tmp_path)
    assert s.today == date(2026, 12, 2)
    assert s.fuzzy_threshold == 1.0


def test_settings_are_immutable(tmp_path):
    with pytest.raises(AttributeError):
        load(tmp_path).mail_backend = "fake"  # type: ignore[misc]
