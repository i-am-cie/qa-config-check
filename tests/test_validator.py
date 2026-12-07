from qa_config_check.schema import FieldSpec
from qa_config_check.validator import apply_defaults, is_valid, validate


def test_valid_config_passes():
    specs = [
        FieldSpec("host", type_=str, nonempty=True),
        FieldSpec("port", type_=int, min=1, max=65535),
        FieldSpec("debug", type_=bool),
        FieldSpec("tags", type_=list),
    ]
    issues = validate({"host": "localhost", "port": 8080, "debug": False, "tags": ["qa"]}, specs)
    assert is_valid(issues) is True
    assert issues == []


def test_missing_required_field():
    specs = [FieldSpec("host", type_=str), FieldSpec("port", type_=int)]
    issues = validate({"host": "localhost"}, specs)
    assert len(issues) == 1
    assert issues[0].code == "missing"
    assert issues[0].key == "port"


def test_type_mismatch_and_bool_not_int():
    specs = [
        FieldSpec("port", type_=int),
        FieldSpec("flag", type_=int),
    ]
    issues = validate({"port": "8080", "flag": True}, specs)
    codes = {(i.key, i.code) for i in issues}
    assert ("port", "type") in codes
    assert ("flag", "type") in codes


def test_enum_choice_check():
    specs = [FieldSpec("env", choices=["dev", "staging", "prod"])]
    issues = validate({"env": "qa"}, specs)
    assert len(issues) == 1
    assert issues[0].code == "enum"


def test_numeric_and_length_range():
    specs = [
        FieldSpec("port", type_=int, min=1, max=1024),
        FieldSpec("name", type_=str, min=2, max=5),
    ]
    issues = validate({"port": 0, "name": "a"}, specs)
    assert {i.code for i in issues} == {"range"}
    assert {i.key for i in issues} == {"port", "name"}


def test_nonempty_rejects_empty():
    specs = [FieldSpec("host", type_=str, nonempty=True), FieldSpec("tags", type_=list, nonempty=True)]
    issues = validate({"host": "   ", "tags": []}, specs)
    assert {i.code for i in issues} == {"empty"}


def test_multiple_issues_collected_without_early_exit():
    specs = [FieldSpec("host", type_=str), FieldSpec("port", type_=int, min=1)]
    issues = validate({"port": 0}, specs)
    codes = sorted(i.code for i in issues)
    assert codes == ["missing", "range"]


def test_optional_field_and_defaults():
    specs = [
        FieldSpec("host", type_=str),
        FieldSpec("retries", required=False, type_=int, default=3),
    ]
    issues = validate({"host": "localhost"}, specs)
    assert is_valid(issues) is True
    merged = apply_defaults({"host": "localhost"}, specs)
    assert merged["retries"] == 3
