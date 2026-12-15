"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    # TODO 1 chỉ duyệt case_id có ở CẢ hai bên
    # TODO 2 đếm 4 ô both_pass, both_fail, fixed, broken; luôn đủ 4 khoá kể cả khi bằng 0
    # (viết xong thì XOÁ dòng raise bên dưới)
    raise NotImplementedError("compare.paired_table")


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    # TODO 1 n = fixed + broken; n == 0 -> 1.0
    # TODO 2 đuôi nhỏ = tổng comb(n, i) với i từ 0 đến min(fixed, broken), chia 2**n
    # TODO 3 hai phía: nhân đôi, chặn trên ở 1.0. Tự thử: (8, 2) -> 0.109375
    # (viết xong thì XOÁ dòng raise bên dưới)
    raise NotImplementedError("compare.mcnemar_exact_p")


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    # TODO cả 3 chuỗi sha bằng nhau sau khi .strip() (tệp .sha256 có ký tự xuống dòng ở cuối)
    # (viết xong thì XOÁ dòng raise bên dưới)
    raise NotImplementedError("compare.same_manifest")


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    # TODO 1 paired = paired_table trên before["case_pass_hat_k"] và after["case_pass_hat_k"]
    # TODO 2 trả các khoá: same_manifest, paired, mcnemar_p, delta_pass_hat_k (after - before, làm tròn 4), regressed_cases
    # TODO 3 regressed_cases: case_id đạt ở before mà trượt ở after, sắp tăng dần
    # (viết xong thì XOÁ dòng raise bên dưới)
    raise NotImplementedError("compare.compare_runs")
