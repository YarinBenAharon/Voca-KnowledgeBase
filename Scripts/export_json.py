
from pathlib import Path
import json

documents = []

for file in Path(".").rglob("*.yaml"):
    documents.append({
        "file": str(file),
        "content": file.read_text(encoding="utf-8")
    })

with open("Exports/kb_export.json", "w") as f:
    json.dump(documents, f, indent=2)

print("Export complete")
