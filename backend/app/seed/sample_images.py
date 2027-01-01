"""Programmatic Pillow generator creating 4 synthetic 1280x800 dashboard sample PNGs."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from app.core.config import get_settings


def _draw_dashboard_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    accent: tuple[int, int, int],
    title: str,
    metric: str,
) -> None:
    draw.rounded_rectangle(box, radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    draw.rectangle((box[0], box[1], box[0] + 8, box[3]), fill=accent)
    draw.text((box[0] + 24, box[1] + 20), title, fill=(100, 116, 139))
    draw.text((box[0] + 24, box[1] + 54), metric, fill=(15, 23, 42))


def _create_sample_png(
    output_path: Path,
    *,
    header_title: str,
    accent: tuple[int, int, int],
    kpis: list[tuple[str, str]],
    banner_warning: str | None = None,
) -> None:
    width, height = 1280, 800
    img = Image.new("RGB", (width, height), color=(248, 250, 252))
    draw = ImageDraw.Draw(img)

    # Top header bar
    draw.rectangle((0, 0, width, 88), fill=(15, 23, 42))
    draw.text((40, 32), header_title, fill=(255, 255, 255))
    draw.rounded_rectangle((1030, 24, 1240, 64), radius=10, fill=accent)
    draw.text((1058, 36), "SYNTHETIC DEMO", fill=(255, 255, 255))

    # Optional highlighted sensitive banner (for demonstrating Canvas redaction)
    top_offset = 120
    if banner_warning:
        draw.rounded_rectangle(
            (40, 108, 1240, 168),
            radius=10,
            fill=(254, 242, 242),
            outline=(239, 68, 68),
            width=3,
        )
        draw.text((64, 128), banner_warning, fill=(185, 28, 28))
        top_offset = 192

    # 3 KPI cards
    card_w = 376
    for idx, (label, metric) in enumerate(kpis[:3]):
        x0 = 40 + idx * (card_w + 36)
        _draw_dashboard_card(draw, (x0, top_offset, x0 + card_w, top_offset + 120), accent, label, metric)

    # Main synthetic bar chart panel
    chart_top = top_offset + 150
    draw.rounded_rectangle(
        (40, chart_top, 820, 750),
        radius=14,
        fill=(255, 255, 255),
        outline=(226, 232, 240),
        width=2,
    )
    draw.text((64, chart_top + 22), "Monthly Performance Breakdown (Synthetic Dataset)", fill=(15, 23, 42))
    bars = [180, 240, 210, 290, 320, 275, 340, 310]
    for i, bar_h in enumerate(bars):
        bx0 = 86 + i * 86
        by1 = 710
        by0 = max(chart_top + 70, by1 - bar_h)
        color = accent if i % 2 == 0 else (124, 58, 237)
        draw.rounded_rectangle((bx0, by0, bx0 + 52, by1), radius=6, fill=color)

    # Side summary panel
    draw.rounded_rectangle(
        (856, chart_top, 1240, 750),
        radius=14,
        fill=(255, 255, 255),
        outline=(226, 232, 240),
        width=2,
    )
    draw.text((880, chart_top + 22), "Architecture & Notes", fill=(15, 23, 42))
    lines = [
        "- Normalized synthetic dataset",
        "- Static PNG raster snapshot",
        "- Zero underlying raw rows",
        "- Safe for Datapot Showcase",
    ]
    for idx, line in enumerate(lines):
        draw.text((880, chart_top + 72 + idx * 38), line, fill=(51, 65, 85))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG", optimize=True)


def ensure_sample_images(samples_dir: Path | None = None) -> list[Path]:
    """Generate the 4 synthetic dashboard sample PNGs if they do not already exist."""
    target_dir = samples_dir or (Path(get_settings().storage_dir).resolve() / "samples")
    target_dir.mkdir(parents=True, exist_ok=True)

    specs = [
        (
            "sample_pbi_retail.png",
            "Power BI — Retail Star Schema Executive Dashboard",
            (37, 99, 235),
            [
                ("STORE COVERAGE", "12 Regions"),
                ("INVENTORY TURNOVER", "6.4x Index"),
                ("REPORT REFRESH", "Automated Daily"),
            ],
            None,
        ),
        (
            "sample_pbi_corp_unmasked.png",
            "Power BI — Corporate Operations Snapshot (Demo Redaction Sample)",
            (37, 99, 235),
            [
                ("INTERNAL UNIT", "Branch North-04"),
                ("QUARTERLY REVENUE", "48.5 Ty VND"),
                ("OWNER CONTACT", "nam.tran@saoviet.vn"),
            ],
            "CONG TY TNHH SAO VIET — DOANH THU QUY: 48.5 TY VND (DRAW REDACTION BOX HERE)",
        ),
        (
            "sample_fabric_lakehouse.png",
            "Microsoft Fabric — Medallion Lakehouse Pipeline Monitor",
            (79, 70, 229),
            [
                ("LAYERS", "Bronze -> Silver -> Gold"),
                ("SPARK NOTEBOOKS", "4 Modular Jobs"),
                ("DIRECT LAKE", "Semantic Ready"),
            ],
            None,
        ),
        (
            "sample_ai_copilot.png",
            "AI & Copilot — Internal Policy Q&A Assistant Evaluation",
            (124, 58, 237),
            [
                ("PROMPT GUARDRAILS", "Grounded Citations"),
                ("TEST SCENARIOS", "40 Synthetic Q&A"),
                ("REVIEW WORKFLOW", "Human-in-the-Loop"),
            ],
            None,
        ),
    ]

    created: list[Path] = []
    for filename, header, accent, kpis, warning in specs:
        path = target_dir / filename
        if not path.exists():
            _create_sample_png(
                path,
                header_title=header,
                accent=accent,
                kpis=kpis,
                banner_warning=warning,
            )
        created.append(path)
    return created
