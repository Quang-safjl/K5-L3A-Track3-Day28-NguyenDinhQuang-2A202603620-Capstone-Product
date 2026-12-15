"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace["checker"]
    gold = trace.get("gold", {})
    slots = gold.get("slots", {})
    steps = trace.get("steps") or {}

    # 1. CHECKER: checker không đọc từ state mà kết quả lại khác state_pass
    if checker.get("read_from") != "state" and checker.get("pass") != checker.get("state_pass"):
        return "CHECKER"

    # 2. lượt đạt
    if checker.get("pass"):
        return None

    voice = steps.get("voice")
    receipt = steps.get("receipt")
    day = (receipt or {}).get("delivered_date")

    # 3. SENSE
    if (voice is None or receipt is None
            or voice.get("order_id") != slots.get("voice_order_id")
            or receipt.get("order_id") != slots.get("receipt_order_id")
            or normalize_date(day) != slots.get("delivered_date")):
        return "SENSE"

    # 4. CONTRACT: đọc đúng nghĩa nhưng sai dạng
    if day is not None and not re.match(DATE_PATTERN, str(day)):
        return "CONTRACT"

    # 5. KNOW
    policy = steps.get("knowledge") or {}
    memory = steps.get("memory") or {}
    if policy.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and memory.get("prior_comp") != gold.get("prior_comp"):
        return "KNOW"

    # 6. DECIDE
    decision = steps.get("decision")
    if (not decision
            or decision.get("outcome") != gold.get("outcome")
            or decision.get("amount") != gold.get("amount")):
        return "DECIDE"

    # 7. còn lại
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    table = {label: 0 for label in LABELS}
    for t in traces:
        tag = tag_failure(t)
        if tag is not None:
            table[tag] += 1
    return table


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    cands = [label for label, n in table.items() if n > 0]
    if not cands:
        return None
    return min(cands, key=lambda label: (-(table[label] / fix_cost[label]), label))


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, Counter] = {}
    for t in traces:
        tag = tag_failure(t)
        if tag is not None:
            out.setdefault(t["kind"], Counter())[tag] += 1
    return {kind: dict(c) for kind, c in out.items()}