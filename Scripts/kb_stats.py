from pathlib import Path

# Repository root
ROOT = Path(__file__).resolve().parent.parent

categories = {
    "Architecture": "Architecture",
    "Components": "Components",
    "Scenarios": "Scenarios",
    "SIP_Patterns": "SIP Patterns",
    "Headers": "Headers",
    "Known_Issues": "Known Issues",
    "Diagnostic_Boundaries": "Diagnostic Boundaries",
    "Troubleshooting_Rules": "Troubleshooting Rules",
    "Troubleshooting_Playbooks": "Playbooks",
    "Investigation_Trees": "Investigation Trees",
    "Escalation_Guides": "Escalation Guides",
    "Examples": "Examples",
    "Templates": "Templates"
}

stats = {}
total_documents = 0

for folder_name, display_name in categories.items():
    folder_path = ROOT / folder_name

    if not folder_path.exists():
        stats[display_name] = 0
        continue

    count = len([
        f for f in folder_path.rglob("*.yaml")
        if not f.name.endswith(".bak")
    ])

    stats[display_name] = count
    total_documents += count

print()
print("=" * 70)
print("VOCA KNOWLEDGE BASE STATISTICS")
print("=" * 70)
print()

for category, count in sorted(stats.items()):
    print(f"{category:<35} {count:>5}")

print()
print("-" * 70)
print(f"{'TOTAL DOCUMENTS':<35} {total_documents:>5}")
print("-" * 70)

# =====================================================
# Maturity Score
# =====================================================

score = 0

if stats.get("Scenarios", 0) >= 7:
    score += 15

if stats.get("Components", 0) >= 6:
    score += 15

if stats.get("Headers", 0) >= 4:
    score += 10

if stats.get("Known Issues", 0) >= 10:
    score += 15

if stats.get("Troubleshooting Rules", 0) >= 10:
    score += 15

if stats.get("Playbooks", 0) >= 5:
    score += 10

if stats.get("Diagnostic Boundaries", 0) >= 5:
    score += 10

if stats.get("Investigation Trees", 0) >= 5:
    score += 5

if stats.get("Escalation Guides", 0) >= 5:
    score += 5

print()
print("=" * 70)
print(f"KB MATURITY SCORE: {score}/100")
print("=" * 70)

if score < 40:
    status = "Early Development"

elif score < 70:
    status = "Growing Knowledge Base"

elif score < 90:
    status = "Azure AI Search Ready"

else:
    status = "Production Ready"

print(f"Status: {status}")
print()

# =====================================================
# Recommendations
# =====================================================

recommendations = []

if stats.get("Known Issues", 0) < 10:
    recommendations.append(
        f"Add {10 - stats.get('Known Issues', 0)} more Known Issues"
    )

if stats.get("Troubleshooting Rules", 0) < 10:
    recommendations.append(
        f"Add {10 - stats.get('Troubleshooting Rules', 0)} more Troubleshooting Rules"
    )

if stats.get("Playbooks", 0) < 5:
    recommendations.append(
        f"Add {5 - stats.get('Playbooks', 0)} more Playbooks"
    )

if stats.get("Investigation Trees", 0) < 5:
    recommendations.append(
        f"Add {5 - stats.get('Investigation Trees', 0)} more Investigation Trees"
    )

if stats.get("Escalation Guides", 0) < 5:
    recommendations.append(
        f"Add {5 - stats.get('Escalation Guides', 0)} more Escalation Guides"
    )

if recommendations:
    print("Recommended Next Actions:")
    print()

    for item in recommendations:
        print(f"  • {item}")

else:
    print("Knowledge Base is ready for Azure AI Search ingestion.")

print()