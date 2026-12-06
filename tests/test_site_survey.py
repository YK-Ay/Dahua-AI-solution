from pathlib import Path

from app.site_survey import checklist, render_markdown


def test_traffic_project_gets_field_survey_items(tmp_path: Path):
    spec = {"project": {"name": "高速项目", "industry": "智慧交管"},
            "requirements": [{"lanes": 20}], "storage": {"retention_days": 90}}
    groups = checklist(spec)
    text = "\n".join(row["item"] for group in groups for row in group["items"])
    assert "车道数" in text
    assert "信号机" in text


def test_render_markdown_contains_operational_sections(tmp_path: Path):
    path = render_markdown({
        "project": {"name": "园区项目", "industry": "智慧园区"},
        "requirements": [{"lanes": 10}],
        "storage": {"retention_days": 30},
    }, tmp_path / "survey.md")
    body = path.read_text(encoding="utf-8")
    assert "供电与网络" in body
    assert "现场记录/照片编号" in body
