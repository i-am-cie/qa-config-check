from qa_config_check.env import coerce, from_environment
from qa_config_check.schema import FieldSpec


def test_coerce_types():
    assert coerce("8080", int) == 8080
    assert coerce("1.5", float) == 1.5
    assert coerce("yes", bool) is True
    assert coerce("off", bool) is False
    assert coerce("localhost", str) == "localhost"


def test_coerce_bad_bool_raises():
    import pytest

    with pytest.raises(ValueError):
        coerce("maybe", bool)


def test_from_environment_parses_values():
    specs = [
        FieldSpec("HOST", type_=str, nonempty=True),
        FieldSpec("PORT", type_=int),
        FieldSpec("RATE", type_=float),
        FieldSpec("DEBUG", type_=bool),
    ]
    environ = {"HOST": "localhost", "PORT": "8080", "RATE": "0.5", "DEBUG": "on"}
    config, issues = from_environment(specs, environ)
    assert issues == []
    assert config == {"HOST": "localhost", "PORT": 8080, "RATE": 0.5, "DEBUG": True}


def test_from_environment_reports_unparseable_and_missing():
    specs = [FieldSpec("HOST", type_=str), FieldSpec("PORT", type_=int)]
    environ = {"PORT": "abc"}
    config, issues = from_environment(specs, environ)
    codes = {(i.key, i.code) for i in issues}
    assert ("PORT", "type") in codes
    assert ("HOST", "missing") in codes
    assert "PORT" not in config
