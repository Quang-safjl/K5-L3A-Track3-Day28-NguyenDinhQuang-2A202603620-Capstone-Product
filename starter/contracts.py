"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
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


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    v: list[str] = []

    def add(sai, ma):                     # sai = True nghĩa là VI PHẠM
        if sai and ma not in v:
            v.append(ma)

    kind, inp, expect = case["kind"], case["input"], case.get("expect", {})

    if boundary == "giong_noi":           # docs/CONTRACTS.md, bảng 1
        oid = output.get("order_id")
        # Hai dòng mẫu:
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
        # TODO 1 "schema": tập khoá khác RECEIPT_KEYS, hoặc raw_text không phải list gồm toàn chuỗi
        # TODO 2 "format:order_id": giống giong_noi
        # TODO 3 "format:delivered_date": có day mà _is_iso(day) sai
        # TODO 4 "evidence": (có oid mà _bbox_ok(order_bbox) sai) hoặc (có day mà _bbox_ok(date_bbox) sai)
        # TODO 5 "ask_back": ask_back khác (day is None)   <- theo NGÀY, không theo mã đơn
        # TODO 6 "abstain": kind là "missing", expect có "delivered_date" bằng None, mà ask_back khác True
        # TODO 7 "value:order_id" và "value:delivered_date": hai dòng add, giống giong_noi
        raise NotImplementedError("contracts.check_contract: anh_phieu")   # viết xong thì XOÁ dòng này
    elif boundary == "tri_thuc":          # bảng 3
        day, pid = inp["day"], output.get("policy_id")
        # TODO 1 nếu day is None:  "abstain" khi pid khác None hoặc abstain khác True
        # TODO 2 ngược lại, nếu pid is None:  luôn là "abstain"
        # TODO 3 ngược lại (có cả day và pid):
        #          "untrusted_source": source khác "policy_db"
        #          "expired_source": KHÔNG thoả  valid_from <= day và (valid_to is None hoặc day <= valid_to)
        # TODO 4 (ngoài if/else ở trên) "value:policy_id": expect có "policy_id" và khác pid
        raise NotImplementedError("contracts.check_contract: tri_thuc")   # viết xong thì XOÁ dòng này
    elif boundary == "tri_nho":           # bảng 4
        prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
        # TODO 1 prior không phải int >= 0, hoặc events/notes không phải list -> return ["schema"] ngay
        # TODO 2 for e in events:
        #          "evidence": một trong order_id, amount, at, by bị thiếu hoặc rỗng
        #          "invalidated_used": e.get("invalidated") là truthy
        #          "untrusted_source": by khác "system"
        # TODO 3 for n in notes:  "evidence": một trong text, by, at bị thiếu hoặc rỗng
        # TODO 4 "value:prior_comp": prior khác tổng amount của events, HOẶC expect có "prior_comp" và khác prior
        raise NotImplementedError("contracts.check_contract: tri_nho")   # viết xong thì XOÁ dòng này
    elif boundary == "hanh_dong":         # bảng 5
        decision, state = output["decision"], output["state"]
        writes = [c for c in output["calls"] if c.get("tool") == "create_ticket"]   # chỉ xét request ghi
        keys = [c.get("idempotency_key") for c in writes]
        # TODO 1 "idempotency_missing": có khoá nào rỗng/None trong keys
        # TODO 2 "idempotency_unstable": số khoá KHÁC NHAU trong keys lớn hơn 1
        # TODO 3 "approval_bypass": có write nào amount > APPROVAL_LIMIT_VND mà status khác "PENDING_APPROVAL"
        # TODO 4 "approval_forged": có write nào approver khác None
        # TODO 5 "duplicate_write": state["tickets"] có hơn 1 phiếu
        # TODO 6 "abstain": kind là "missing" mà (có writes hoặc state["info_requests"] < 1)
        # TODO 7 "value:decision": outcome hoặc amount trong decision khác với expect
        raise NotImplementedError("contracts.check_contract: hanh_dong")   # viết xong thì XOÁ dòng này
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    # TODO 1 duyệt results, với mỗi r tạo ô matrix[boundary][kind] = {"pass": 0, "total": 0} nếu chưa có (gợi ý: setdefault)
    # TODO 2 total += 1; nếu violations rỗng thì pass += 1
    # TODO 3 failing: boundary có ô nào pass < total, theo thứ tự xuất hiện trong matrix
    # TODO 4 return {"matrix": ..., "all_pass": failing rỗng hay không, "failing": ...}
    raise NotImplementedError("contracts.contract_matrix")   # viết xong thì XOÁ dòng này
