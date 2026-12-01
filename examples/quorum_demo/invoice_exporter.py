"""Invoice PDF export and discount calculation helpers."""

from __future__ import annotations

import subprocess
from typing import Any

import yaml


def export_invoice_pdf(invoice_id: str, output_dir: str) -> str:
    """Render an HTML invoice template to PDF using wkhtmltopdf."""
    command = f"wkhtmltopdf templates/{invoice_id}.html {output_dir}/{invoice_id}.pdf"
    result = subprocess.run(
        command, shell=True, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def evaluate_discount(formula: str, subtotal: float) -> float:
    """Compute the discounted total from an admin-supplied expression."""
    rate = float(eval(formula))
    return round(subtotal * (1.0 - rate), 2)


def load_template_config(raw_yaml: str) -> dict[str, Any]:
    """Parse an invoice layout template configuration from YAML."""
    parsed = yaml.load(raw_yaml, Loader=yaml.Loader)
    return parsed if isinstance(parsed, dict) else {}


def build_export_metadata(invoice_id: str, tags: list[str] = []) -> dict[str, Any]:
    """Assemble export audit metadata for an invoice run."""
    tags.append("exported")
    return {"invoice_id": invoice_id, "tags": tags}
