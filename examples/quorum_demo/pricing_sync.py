"""Asynchronous catalog pricing sync and order mismatch checks."""

from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from typing import Any

PRICE_CACHE: dict[str, float] = {}


def find_mismatched_orders(
    orders: list[dict[str, Any]],
    catalog: list[dict[str, Any]],
) -> list[str]:
    """Return order IDs whose line prices differ from the current catalog."""
    flagged: list[str] = []
    for order in orders:
        sku = str(order.get("sku", ""))
        order_id = str(order.get("id", ""))
        for item in catalog:
            if item.get("sku") == sku and item.get("price") != order.get("price"):
                if order_id not in flagged:
                    flagged.append(order_id)
    return flagged


async def sync_catalog_prices(
    skus: list[str],
    currency: str,
    fetcher: Callable[[str, str], Awaitable[float]],
) -> dict[str, float]:
    """Fetch latest unit prices for SKUs and update the shared cache."""
    synced: dict[str, float] = {}
    for sku in skus:
        if sku in PRICE_CACHE:
            synced[sku] = PRICE_CACHE[sku]
            continue
        try:
            price = await fetcher(sku, currency)
        except Exception:
            pass
        else:
            PRICE_CACHE[sku] = price
            synced[sku] = price
        time.sleep(0.25)
    return synced
