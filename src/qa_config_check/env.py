"""Parse configuration values from environment variables.

Environment variables are always strings; this module coerces them to the
schema-declared types and reports unparseable values as issues.
"""

import os
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from .schema import FieldSpec
from .validator import Issue, validate

_TRUE = {"true", "1", "yes", "on"}
_FALSE = {"false", "0", "no", "off"}


def coerce(raw: str, type_: Any) -> Any:
    """Coerce a string ``raw`` to ``type_``.

    Raises:
        ValueError: if the raw value cannot be converted.
    """
    if type_ is None or type_ is str:
        return raw
    if type_ is int:
        return int(raw)
    if type_ is float:
        return float(raw)
    if type_ is bool:
        lowered = raw.strip().lower()
        if lowered in _TRUE:
            return True
        if lowered in _FALSE:
            return False
        raise ValueError(f"cannot interpret {raw!r} as bool")
    return raw


def from_environment(
    specs: Sequence[FieldSpec],
    environ: Mapping[str, str] = None,
) -> Tuple[Dict[str, Any], List[Issue]]:
    """Build a config dict from environment variables and validate it.

    Args:
        specs: field specifications describing expected variables.
        environ: mapping to read from; defaults to ``os.environ``.

    Returns:
        ``(config, issues)`` where ``config`` holds successfully coerced
        values and ``issues`` collects parse and validation problems.
    """
    if environ is None:
        environ = os.environ

    config: Dict[str, Any] = {}
    issues: List[Issue] = []

    for spec in specs:
        if spec.key not in environ:
            continue
        raw = environ[spec.key]
        try:
            config[spec.key] = coerce(raw, spec.type_)
        except ValueError as exc:
            issues.append(Issue(spec.key, "type", f"unparseable value {raw!r}: {exc}"))

    issues.extend(validate(config, specs))
    return config, issues
