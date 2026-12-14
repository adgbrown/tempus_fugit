import json
from pathlib import Path


entries = json.loads(Path(__file__).with_name("mottos.json").read_text(encoding="utf-8"))
assert len(entries) == 50, f"Expected 50 mottos, found {len(entries)}"

required = ("original", "english", "source")
for index, entry in enumerate(entries, start=1):
    missing = [field for field in required if not isinstance(entry.get(field), str) or not entry[field].strip()]
    assert not missing, f"Motto {index:02} is missing: {', '.join(missing)}"
    attribution = entry.get("attribution")
    assert attribution is None or (
        isinstance(attribution, str) and attribution.strip()
    ), f"Motto {index:02} has an empty attribution"

approved = [entry.get("approved") for entry in entries]
assert approved == [True] * 50, "All 50 mottos must be marked approved"

print("Validated 50 motto entries with original, English, and source fields.")
