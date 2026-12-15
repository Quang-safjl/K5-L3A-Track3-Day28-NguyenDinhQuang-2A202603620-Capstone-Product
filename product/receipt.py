"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")
_DATE_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d")


def _to_iso(raw: str) -> str | None:
    """Đọc dd/mm/yyyy, dd-mm-yyyy hoặc yyyy-mm-dd, trả ISO; không đọc được -> None."""
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            raw = d.group(1)
            if "▒" in raw:                       # ký tự bị che: bỏ qua khối này
                continue
            value = _to_iso(raw)
            if value is None:                    # chuỗi lạ: không chuyển đi tiếp
                continue
            out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out