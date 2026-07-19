
from pathlib import Path

required = ["id", "type", "name"]

for file in Path(".").rglob("*.yaml"):
    text = file.read_text(encoding="utf-8")

    missing = [
        field for field in required
        if field not in text and "template" not in str(file).lower()
    ]

    if missing:
        print(f"[ERROR] {file} missing {missing}")

print("Validation complete")
