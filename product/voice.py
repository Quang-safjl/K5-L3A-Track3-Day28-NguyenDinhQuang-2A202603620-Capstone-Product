"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# "không" đã bỏ khỏi FILLERS: nó là chữ số 0, không phải từ đệm
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_candidate(transcript: str, m: re.Match) -> tuple[str | None, str]:
    """Đọc các chữ số nói sau 'đê hát'. Trả (mã hoặc None nếu chưa đủ 3 số, evidence)."""
    digits: list[str] = []
    end = m.end()
    for tok in _TOKEN.finditer(transcript, m.end()):
        word = tok.group(0).lower()
        if word in WORD2DIGIT:
            digits.append(WORD2DIGIT[word])
            end = tok.end()
        elif word in FILLERS:
            continue
        else:
            break
        if len(digits) == 3:
            break
    if len(digits) == 3:
        # cắt thẳng từ transcript gốc nên evidence luôn là chuỗi con
        return "DH-" + "".join(digits), transcript[m.start():end]
    return None, ""


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}

    # Gom mọi lần nhắc mã (cả hai cách nói) kèm vị trí, rồi lấy lần nhắc SAU CÙNG
    cands: list[tuple[int, str | None, float, str]] = []
    for m in _WRITTEN.finditer(transcript):
        cands.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))
    for m in _SPOKEN.finditer(transcript):
        oid, ev = _spoken_candidate(transcript, m)
        cands.append((m.start(), oid, 0.8, ev))
    if not cands:
        return out

    _, oid, conf, ev = max(cands, key=lambda c: c[0])
    if oid is None:                      # lần nhắc cuối chưa đủ 3 số -> hỏi lại
        return out
    out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out