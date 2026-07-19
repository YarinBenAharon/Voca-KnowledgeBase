from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT / "Exports" / "search_documents.json"

SEARCHABLE_FOLDERS = [
    "Architecture",
    "Components",
    "Scenarios",
    "SIP_Patterns",
    "Headers",
    "Known_Issues",
    "Diagnostic_Boundaries",
    "Troubleshooting_Rules",
    "Troubleshooting_Playbooks",
    "Investigation_Trees",
    "Escalation_Guides",
    "Examples",
]

documents = []


def extract_field(content: str, field: str):
    pattern = rf"^{field}:\s*(.+)$"
    match = re.search(pattern, content, re.MULTILINE)

    if match:
        return match.group(1).strip()

    return None


for folder in SEARCHABLE_FOLDERS:

    folder_path = ROOT / folder

    if not folder_path.exists():
        continue

    for file in folder_path.rglob("*.yaml"):

        if file.name.endswith(".bak"):
            continue

        content = file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        doc_id = extract_field(content, "id")
        doc_type = extract_field(content, "type")
        doc_name = extract_field(content, "name")

        if not doc_id:
            doc_id = file.stem

        if not doc_type:
            doc_type = folder.lower()

        if not doc_name:
            doc_name = (
                file.stem
                .replace("_", " ")
                .replace("-", " ")
                .title()
            )

        documents.append({
            "id": doc_id,
            "type": doc_type,
            "name": doc_name,
            "category": folder,
            "source_file": str(file.relative_to(ROOT)),
            "content": content,
            "content_length": len(content),
        })

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        documents,
        f,
        indent=2,
        ensure_ascii=False
    )

print()
print("=" * 70)
print("SEARCH DOCUMENT BUILD COMPLETE")
print("=" * 70)
print()

print(f"Documents Created: {len(documents)}")
print(f"Output File: {OUTPUT_FILE}")
print()

print("FIRST 10 DOCUMENTS")
print("-" * 70)

for d in documents[:10]:
    print(
        f"{d['id']:<12}"
        f"{d['type']:<25}"
        f"{d['name']}"
    )

print()

categories = {}

for d in documents:
    categories[d["category"]] = (
        categories.get(d["category"], 0) + 1
    )

print("=" * 70)
print("CATEGORY BREAKDOWN")
print("=" * 70)

for category in sorted(categories.keys()):
    print(
        f"{category:<35}"
        f"{categories>5}"
    )

print()
print("-" * 70)

total_size = sum(
    d["content_length"]
    for d in documents
)

print(
    f"{'TOTAL DOCUMENTS':<35}"
    f"{len(documents):>5}"
)

print(
    f"{'TOTAL CONTENT SIZE':<35}"
    f"{total_size:>5} chars"
)

print("-" * 70)

print()
print("✅ Search document export completed successfully.")
print("✅ Ready for Azure AI Search ingestion.")