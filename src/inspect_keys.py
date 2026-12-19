import json
from pathlib import Path

BASE = Path("data/pulse/data")
SECTIONS = [
    "aggregated/transaction", "aggregated/user", "aggregated/merchant",
    "map/transaction/hover", "map/user/hover", "map/merchant/hover",
    "top/transaction", "top/user", "top/merchant",
]

for section in SECTIONS:
    root = BASE / section / "country" / "india" / "state"
    files = sorted(root.glob("*/*/*.json"))
    print("=" * 70)
    print(section, "->", len(files), "files")
    if not files:
        print("NO FILES FOUND at", root)
        continue
    texts = [f.read_text(encoding="utf-8") for f in files]
    with_amount = sum('"amount"' in t for t in texts)
    print("files containing amount:", with_amount)
    print("last file:", files[-1].relative_to(BASE))
    print(texts[-1][:600])