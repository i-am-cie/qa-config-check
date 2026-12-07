from qa_config_check.report import render_markdown, summarize
from qa_config_check.validator import Issue


def test_summarize_counts_by_code():
    issues = [
        Issue("host", "missing", "required field is absent"),
        Issue("port", "type", "expected int, got str"),
        Issue("env", "enum", "value 'qa' not in allowed [...]"),
    ]
    stats = summarize(issues)
    assert stats["total"] == 3
    assert stats["by_code"] == {"missing": 1, "type": 1, "enum": 1}


def test_render_markdown_valid_and_invalid():
    valid_md = render_markdown([])
    assert "Configuration is valid." in valid_md

    issues = [Issue("port", "range", "below minimum 1")]
    md = render_markdown(issues)
    assert "Issues: 1" in md
    assert "**port**" in md
    assert "range" in md
