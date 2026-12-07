"""Issue summary and Markdown rendering for config validation."""

from collections import Counter
from typing import Sequence

from .validator import Issue


def summarize(issues: Sequence[Issue]) -> dict:
    """Return total count and per-code breakdown."""
    counts = Counter(issue.code for issue in issues)
    return {"total": len(issues), "by_code": dict(counts)}


def render_markdown(issues: Sequence[Issue]) -> str:
    """Render a Markdown report listing every issue."""
    stats = summarize(issues)
    lines = [
        "# Config Check Report",
        "",
        f"- Issues: {stats['total']}",
        "",
    ]
    if not issues:
        lines.append("Configuration is valid.")
        return "\n".join(lines)

    for code, count in sorted(stats["by_code"].items()):
        lines.append(f"- {code}: {count}")
    lines.append("")
    lines.append("## Issues")
    lines.append("")
    for issue in issues:
        lines.append(f"- **{issue.key}** ({issue.code}) — {issue.message}")
    return "\n".join(lines)
