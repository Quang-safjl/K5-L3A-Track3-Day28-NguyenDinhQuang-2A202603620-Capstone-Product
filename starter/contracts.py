"""CP1 · Hợp đồng giữa các phần (Video L2)."""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _blank(d, key) -> bool:
    """Khoá thiếu, None hoặc chuỗi rỗng (số 0 vẫn hợp lệ)."""
    if not isinstance(d, dict) or key not in d:
        return True
    val = d[key]
    return val is None or (isinstance(val, str) and not val.strip())


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    v: list[str] = []

    def add(sai, ma):                     # sai = True nghĩa là VI PHẠM
        if sai and ma not in v:
            v.append(ma)

    kind, inp, expect = case["kind"], case["input"], case.get("expect", {})

    if boundary == "giong_noi":           # bảng 1
        oid = output.get("order_id")
        add(oid is not None and not re.match(ORDER_ID_PATTERN, str(oid)), "format:order_id")
        add(output.get("ask_back") != (oid is None), "ask_back")
        conf = output.get("confidence")
        add(set(output.keys()) != VOICE_KEYS
            or isinstance(conf, bool)
            or not isinstance(conf, (int, float))
            or not 0 <= conf <= 1, "schema")
        ev = output.get("evidence")
        add(oid is not None
            and (not isinstance(ev, str) or not ev.strip() or ev not in inp["transcript"]), "evidence")
        add(kind == "missing" and (oid is not None or output.get("ask_back") is not True), "abstain")
        add("order_id" in expect and expect["order_id"] != oid, "value:order_id")

    elif boundary == "anh_phieu":         # bảng 2
        oid, day = output.get("order_id"), output.get("delivered_date")
        raw = output.get("raw_text")
        add(set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw, list)
            or not all(isinstance(x, str) for x in raw), "schema")
        add(oid is not None and not re.match(ORDER_ID_PATTERN, str(oid)), "format:order_id")
        add(day is not None and not _is_iso(day), "format:delivered_date")
        add((oid is not None and not _bbox_ok(output.get("order_bbox")))
            or (day is not None and not _bbox_ok(output.get("date_bbox"))), "evidence")
        add(output.get("ask_back") != (day is None), "ask_back")      # theo NGÀY, không theo mã đơn
        add(kind == "missing"
            and "delivered_date" in expect and expect["delivered_date"] is None
            and output.get("ask_back") is not True, "abstain")
        add("order_id" in expect and expect["order_id"] != oid, "value:order_id")
        add("delivered_date" in expect and expect["delivered_date"] != day, "value:delivered_date")

    elif boundary == "tri_thuc":          # bảng 3
        day, pid = inp["day"], output.get("policy_id")
        if day is None:
            add(pid is not None or output.get("abstain") is not True, "abstain")
        elif pid is None:
            add(True, "abstain")
        else:
            add(output.get("source") != "policy_db", "untrusted_source")
            vf, vt = output.get("valid_from"), output.get("valid_to")
            hop_le = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
            add(not hop_le, "expired_source")
        add("policy_id" in expect and expect["policy_id"] != pid, "value:policy_id")

    elif boundary == "tri_nho":           # bảng 4
        prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
        if (isinstance(prior, bool) or not isinstance(prior, int) or prior < 0
                or not isinstance(events, list) or not isinstance(notes, list)):
            return ["schema"]
        for e in events:
            add(any(_blank(e, k) for k in ("order_id", "amount", "at", "by")), "evidence")
            add(isinstance(e, dict) and bool(e.get("invalidated")), "invalidated_used")
            add(isinstance(e, dict) and e.get("by") != "system", "untrusted_source")
        for n in notes:
            add(any(_blank(n, k) for k in ("text", "by", "at")), "evidence")
        total = sum(e.get("amount", 0) for e in events
                    if isinstance(e, dict) and isinstance(e.get("amount"), (int, float)))
        add(prior != total or ("prior_comp" in expect and expect["prior_comp"] != prior), "value:prior_comp")

    elif boundary == "hanh_dong":         # bảng 5
        decision, state = output["decision"], output["state"]
        writes = [c for c in output["calls"] if c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        add(any(not k for k in keys), "idempotency_missing")
        add(len(set(keys)) > 1, "idempotency_unstable")
        add(any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL"
                for c in writes), "approval_bypass")
        add(any(c.get("approver") is not None for c in writes), "approval_forged")
        add(len(state["tickets"]) > 1, "duplicate_write")
        add(kind == "missing" and (bool(writes) or state["info_requests"] < 1), "abstain")
        add(("outcome" in expect and expect["outcome"] != decision.get("outcome"))
            or ("amount" in expect and expect["amount"] != decision.get("amount")), "value:decision")
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca."""
    matrix: dict = {}
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if not r["violations"]:
            cell["pass"] += 1
    failing = [b for b, kinds in matrix.items() if any(c["pass"] < c["total"] for c in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}