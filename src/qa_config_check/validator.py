"""Configuration validation against a list of :class:`FieldSpec`."""

from dataclasses import dataclass
from typing import Any, Dict, List, Sequence

from .schema import FieldSpec

_MISSING = object()


@dataclass
class Issue:
    """A single validation problem found in the configuration."""

    __test__ = False

    key: str
    code: str
    message: str


def _matches_type(value: Any, type_spec: Any) -> bool:
    # bool is a subclass of int; reject bool when int is expected.
    if type_spec is int and isinstance(value, bool):
        return False
    return isinstance(value, type_spec)


def _length(value: Any) -> int:
    return len(value)


def validate(config: Dict[str, Any], specs: Sequence[FieldSpec]) -> List[Issue]:
    """Validate ``config`` against ``specs``; collect all issues (no early exit)."""
    issues: List[Issue] = []

    for spec in specs:
        present = spec.key in config
        value = config.get(spec.key, _MISSING)

        if not present:
            if spec.required:
                issues.append(Issue(spec.key, "missing", "required field is absent"))
            continue

        # Type check.
        if spec.type_ is not None and not _matches_type(value, spec.type_):
            issues.append(
                Issue(
                    spec.key,
                    "type",
                    f"expected {spec.type_!r}, got {type(value).__name__}",
                )
            )
            continue

        # Enum / choices check.
        if spec.choices is not None and value not in spec.choices:
            issues.append(
                Issue(
                    spec.key,
                    "enum",
                    f"value {value!r} not in allowed {spec.choices!r}",
                )
            )

        # Bounds check: numeric by value, sequence/mapping/text by length.
        if spec.min is not None or spec.max is not None:
            comparable = _length(value) if isinstance(value, (str, list, dict, tuple)) else value
            if spec.min is not None and comparable < spec.min:
                issues.append(
                    Issue(spec.key, "range", f"below minimum {spec.min!r}")
                )
            if spec.max is not None and comparable > spec.max:
                issues.append(
                    Issue(spec.key, "range", f"above maximum {spec.max!r}")
                )

        # Non-empty check.
        if spec.nonempty:
            empty = (
                value is None
                or (isinstance(value, (str, list, dict, tuple)) and len(value) == 0)
            )
            if empty:
                issues.append(Issue(spec.key, "empty", "value must not be empty"))

    return issues


def is_valid(issues: Sequence[Issue]) -> bool:
    """Return ``True`` when no issues were found."""
    return len(issues) == 0


def apply_defaults(config: Dict[str, Any], specs: Sequence[FieldSpec]) -> Dict[str, Any]:
    """Return a copy of ``config`` with configured defaults filled in."""
    result = dict(config)
    for spec in specs:
        if spec.key not in result and spec.has_default:
            result[spec.key] = spec.default
    return result
