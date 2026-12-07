"""Field specification for the configuration schema.

Pure Python stdlib, no third-party runtime dependency.
"""

from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple, Union

# Sentinel meaning "no default was configured" (distinct from default=None).
_MISSING = object()

TypeSpec = Union[type, Tuple[type, ...]]


@dataclass
class FieldSpec:
    """One expected configuration field.

    Attributes:
        key: dotted or flat key name looked up in the config mapping.
        required: missing field is reported when ``True``.
        type_: expected Python type(s); ``bool`` is checked before ``int`` so
            a boolean is not mistakenly accepted as an integer.
        choices: allowed discrete values (enum).
        min: inclusive lower bound for numbers / length for sequences.
        max: inclusive upper bound for numbers / length for sequences.
        nonempty: reject empty string / list / dict when ``True``.
        default: value used when the field is absent and not required.
    """

    key: str
    required: bool = True
    type_: Optional[TypeSpec] = None
    choices: Optional[List[Any]] = None
    min: Optional[Any] = None
    max: Optional[Any] = None
    nonempty: bool = False
    default: Any = field(default=_MISSING)

    @property
    def has_default(self) -> bool:
        return self.default is not _MISSING
