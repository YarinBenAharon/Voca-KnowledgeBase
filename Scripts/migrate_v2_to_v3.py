from pathlib import Path
import shutil

ROOT = Path(".")

PREFIX_MAP = {
    "Scenarios": "SCN",
    "Components": "CMP",
    "Headers": "HDR",
    "Known_Issues": "ISS",
    "Diagnostic_Boundaries": "BND",
    "Troubleshooting_Rules": "RUL",
    "Troubleshooting_Playbooks": "PBK",
    "Investigation_Trees": "TREE",
    "SIP_Patterns": "PAT",
    "Escalation_Guides": "ESC",
    "Architecture": "ARC",
    "Examples": "EXM",
}

TYPE_MAP = {
    "Scenarios": "scenario",
    "Components": "component",
    "Headers": "header",
    "Known_Issues": "issue",
    "Diagnostic_Boundaries": "boundary",
    "Troubleshooting_Rules": "rule",
    "Troubleshooting_Playbooks": "playbook",
    "Investigation_Trees": "investigation_tree",
    "SIP_Patterns": "sip_pattern",
    "Escalation_Guides": "escalation",
    "Architecture": "architecture",
    "Examples": "example",
}

counters = {v: 1 for v in PREFIX_MAP.values()}

updated = 0

for file in ROOT.rglob("*.yaml"):

    if "Templates" in str(file):
        continue

    text = file.read_text(encoding="utf-8")

    parent = file.parent.name

    prefix = PREFIX_MAP.get(parent)
    obj_type = TYPE_MAP.get(parent)

    if not prefix or not obj_type:
        continue

    lines = text.splitlines()

    has_id = any(line.startswith("id:") for line in lines)
    has_type = any(line.startswith("type:") for line in lines)
    has_name = any(line.startswith("name:") for line in lines)

    additions = []

    if not has_id:
        additions.append(f"id: {prefix}-{counters03d}")
        counters[prefix] += 1

    if not has_type:
        additions.append(f"type: {obj_type}")

    if not has_name:
        name = file.stem.replace("_", " ").replace("-", " ")
        additions.append(f"name: {name.title()}")

    if additions:

        backup = file.with_suffix(file.suffix + ".bak")

        if not backup.exists():
            shutil.copy2(file, backup)

        new_content = "\n".join(additions)
        new_content += "\n\n"
        new_content += text

        file.write_text(new_content, encoding="utf-8")

        updated += 1

        print(f"[UPDATED] {file}")

print()
print("===================================")
print(f"Documents Updated: {updated}")
print("Migration Complete")
print("===================================")