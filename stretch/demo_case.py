"""Chạy một ca của slice trên sản phẩm hiện tại để demo. Dùng: python stretch/demo_case.py C-021 [seed]

Chỉ đọc data/my_slice, không ghi vào results/.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    case_id, seed = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 11
    pack = load_slice(ROOT / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == case_id), None)
    if case is None:
        print(f"Không có ca {case_id} trong slice")
        return 1
    t = run_case(case, pack["world"], seed, load_parts("product"))
    s = t["steps"]
    print(f"== {case_id} · seed {seed}")
    print("KHÁCH NÓI :", case["voice"]["transcript"])
    print("ẢNH PHIẾU :", *[b["text"] for b in case["receipt"]["blocks"]], sep="\n   ")
    print("MÃ ĐƠN    :", s["voice"]["order_id"], "(giọng nói) |", s["receipt"]["order_id"], "(phiếu)")
    print("NGÀY GIAO :", s["receipt"]["delivered_date"])
    print("ĐIỀU KHOẢN:", s["knowledge"].get("policy_id"))
    print("QUYẾT ĐỊNH:", s["decision"]["outcome"], f"{s['decision']['amount']:,}đ".replace(",", "."))
    print("SỐ LẦN GỬI:", len(s["tool_requests"]), "| SỐ PHIẾU TRÊN MÁY CHỦ:", len(t["final_state"]["tickets"]))
    print(json.dumps(t["final_state"]["tickets"], ensure_ascii=False, indent=1))
    print("CHECKER   :", "ĐẠT" if t["checker"]["pass"] else t["checker"]["reasons"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
