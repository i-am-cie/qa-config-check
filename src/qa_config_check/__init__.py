"""Offline deterministic configuration validation for QA.

Pure Python stdlib, no third-party runtime dependencies.
"""

from . import env, report, schema, validator
from .schema import FieldSpec
from .validator import Issue, apply_defaults, is_valid, validate

__version__ = "0.1.0"

__all__ = [
    "env",
    "report",
    "schema",
    "validator",
    "FieldSpec",
    "Issue",
    "apply_defaults",
    "is_valid",
    "validate",
    "__version__",
]
