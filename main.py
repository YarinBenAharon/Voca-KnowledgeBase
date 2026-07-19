from pathlib import Path
import textwrap
import json

ROOT = Path(".")

folders = [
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
    "Examples",
    "Templates",
    "Escalation_Guides",
    "Source_Of_Truth",
    "Schemas",
    "Scripts",
    "Exports",
]

for folder in folders:
    (ROOT / folder).mkdir(parents=True, exist_ok=True)

files = {

# ====================================================
# ARCHITECTURE
# ====================================================

"Architecture/platform_overview.yaml": """
id: ARC-001
type: architecture
name: Platform Overview

metadata:
  product: Voca
  category: architecture
  confidence: 1.0

components:
  - customer_dr_sbc
  - voca_sbc
  - voca_ivr
  - freeswitch
  - worker_app
  - microsoft_teams
""",

"Architecture/responsibility_matrix.yaml": """
id: ARC-002
type: architecture
name: Responsibility Matrix

ownership:

  voca_ivr:
    responsible_for:
      - queue_logic
      - worker_selection
      - skill_evaluation

  freeswitch:
    responsible_for:
      - outbound_dialing
      - call_execution

  voca_sbc:
    responsible_for:
      - sip_transport
      - sip_routing
      - refer_processing

  customer_dr_sbc:
    responsible_for:
      - teams_routing
      - provider_routing
""",

# ====================================================
# COMPONENTS
# ====================================================

"Components/voca_ivr.yaml": """
id: CMP-001
type: component
name: Voca IVR

source_of_truth:
  - IVR Logs

responsible_for:
  - queue_logic
  - worker_selection
  - destination_selection

not_responsible_for:
  - sip_routing
  - teams_connectivity
""",

"Components/freeswitch.yaml": """
id: CMP-002
type: component
name: FreeSWITCH

responsible_for:
  - outbound_dialing
  - call_execution

inputs:
  - X-DispatchDest

not_responsible_for:
  - worker_selection
""",

"Components/voca_sbc.yaml": """
id: CMP-003
type: component
name: Voca SBC

responsible_for:
  - sip_routing
  - sip_transport
  - message_manipulation
  - refer_handling
""",

"Components/customer_dr_sbc.yaml": """
id: CMP-004
type: component
name: Customer DR SBC

responsible_for:
  - teams_connectivity
  - provider_connectivity
""",

"Components/microsoft_teams.yaml": """
id: CMP-005
type: component
name: Microsoft Teams

responsible_for:
  - user_policies
  - call_permissions
  - forwarding_rules
""",

"Components/worker_app.yaml": """
id: CMP-006
type: component
name: Worker App

special_behavior:

  live_monitoring:
    auto_answer_when:
      from_display_name: BargeIn
""",

# ====================================================
# SCENARIOS
# ====================================================

"Scenarios/blind_transfer.yaml": """
id: SCN-001
type: scenario
name: Blind Transfer

sip_patterns:
  - REFER

success:
  - NOTIFY SIP/2.0 200 OK
""",

"Scenarios/attended_transfer.yaml": """
id: SCN-002
type: scenario
name: Attended Transfer

sip_patterns:
  - REFER
  - Replaces
  - reINVITE

headers:
  - X-SendDNIS
""",

"Scenarios/basic_queue.yaml": """
id: SCN-003
type: scenario
name: Basic Queue

headers:
  - X-DispatchDest
  - X-SendDNIS
  - X-MS-RoutingPolicies
""",

"Scenarios/skill_queue.yaml": """
id: SCN-004
type: scenario
name: Skill Queue

same_as:
  - SCN-003

difference:
  worker_selected_by_skill_logic
""",

"Scenarios/live_monitoring.yaml": """
id: SCN-005
type: scenario
name: Live Monitoring

identifier:
  from_display_name: BargeIn

known_failures:
  - teams_blocks_anonymous_calls
""",

"Scenarios/worker_app_outbound.yaml": """
id: SCN-006
type: scenario
name: Worker App Outbound

components_not_used:
  - voca_sbc
  - voca_ivr
  - freeswitch
""",

"Scenarios/call_on_behalf_of_queue.yaml": """
id: SCN-007
type: scenario
name: Call On Behalf Of Queue

requirements:
  - teams_route
  - sbc_manipulation

caller_identity:
  queue_number
""",

# ====================================================
# HEADERS
# ====================================================

"Headers/X-SendDNIS.yaml": """
id: HDR-001
type: header
name: X-SendDNIS

purpose:
  Control caller identity
""",

"Headers/X-DispatchDest.yaml": """
id: HDR-002
type: header
name: X-DispatchDest

purpose:
  Dispatch destination
""",

"Headers/X-MS-RoutingPolicies.yaml": """
id: HDR-003
type: header
name: X-MS-RoutingPolicies

purpose:
  Disable Teams forwarding
""",

"Headers/X-Voca-CallID.yaml": """
id: HDR-004
type: header
name: X-Voca-CallID

purpose:
  Correlation identifier
""",

# ====================================================
# ISSUES
# ====================================================

"Known_Issues/live_monitoring_not_answered.yaml": """
id: ISS-001
type: issue
name: Live Monitoring Not Answered

root_cause:
  Teams anonymous call blocking
""",

"Known_Issues/queue_voicemail.yaml": """
id: ISS-002
type: issue
name: Queue Call Voicemail

root_cause:
  Missing X-MS-RoutingPolicies
""",

# ====================================================
# BOUNDARIES
# ====================================================

"Diagnostic_Boundaries/worker_selection.yaml": """
id: BND-001
type: boundary
name: Worker Selection

question:
  Why was Worker A selected?

answerable_from_sbc:
  false

investigate:
  IVR Logs
""",

"Diagnostic_Boundaries/monitor_mode.yaml": """
id: BND-002
type: boundary
name: Monitor Mode

question:
  Listen Whisper or BargeIn?

answerable_from_sbc:
  false
""",

# ====================================================
# RULES
# ====================================================

"Troubleshooting_Rules/transfer_success.yaml": """
id: RUL-001
type: rule
name: Transfer Success

conditions:
  - REFER
  - NOTIFY SIP/2.0 200 OK

confidence:
  98
""",

"Troubleshooting_Rules/no_sbc_logs.yaml": """
id: RUL-002
type: rule
name: No SBC Logs

conclusion:
  Investigate Microsoft Teams

confidence:
  95
""",

# ====================================================
# PLAYBOOKS
# ====================================================

"Troubleshooting_Playbooks/queue_call_failed.yaml": """
id: PBK-001
type: playbook
name: Queue Call Failed

steps:
  - verify_dispatch
  - verify_freeswitch
  - verify_dr_sbc
  - verify_teams
""",

"Troubleshooting_Playbooks/live_monitoring_failed.yaml": """
id: PBK-002
type: playbook
name: Live Monitoring Failed

steps:
  - verify_invite
  - verify_bargein
  - verify_teams_policy
""",

# ====================================================
# TREES
# ====================================================

"Investigation_Trees/queue_flow.yaml": """
id: TREE-001
type: tree
name: Queue Investigation

start:
  dispatch_created

yes:
  freeswitch_created_call

no:
  investigate_ivr
""",

# ====================================================
# ESCALATION
# ====================================================

"Escalation_Guides/worker_selection.yaml": """
id: ESC-001
type: escalation
name: Worker Selection

escalate_to:
  IVR Team

reason:
  Worker selection occurs inside IVR
""",

"Escalation_Guides/teams_blocked_call.yaml": """
id: ESC-002
type: escalation
name: Teams Blocked Call

escalate_to:
  Teams Administrator

reason:
  Call never reached SBC
""",

# ====================================================
# SOURCE OF TRUTH
# ====================================================

"Source_Of_Truth/source_of_truth.yaml": """
worker_selection:
  source: IVR Logs

queue_dispatch:
  source: IVR Logs

transfer_completion:
  source: SBC Logs

teams_blocking:
  source: Teams Admin Center

live_monitor_mode:
  source: Application Logs
""",

# ====================================================
# EXAMPLES
# ====================================================

"Examples/live_monitoring_example.yaml": """
scenario: Live Monitoring

known_good:
  from_name: BargeIn
  outcome: auto_answer
""",

# ====================================================
# TEMPLATES
# ====================================================

"Templates/scenario_template.yaml": """
id:
type: scenario
name:

business_goal:

headers:

sip_patterns:

success_indicators:

common_failures:
""",

"Templates/issue_template.yaml": """
id:
type: issue
name:

symptom:

root_cause:

resolution:
""",

}

for path, content in files.items():
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)

    with open(target, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).strip() + "\n")

# ====================================================
# AZURE SEARCH SCHEMA
# ====================================================

azure_schema = {
    "name": "voca-kb",
    "fields": [
        {
            "name": "id",
            "type": "Edm.String",
            "key": True
        },
        {
            "name": "type",
            "type": "Edm.String",
            "searchable": True
        },
        {
            "name": "name",
            "type": "Edm.String",
            "searchable": True
        },
        {
            "name": "content",
            "type": "Edm.String",
            "searchable": True
        }
    ]
}

with open("Schemas/azure_search_schema.json", "w") as f:
    json.dump(azure_schema, f, indent=2)

# ====================================================
# VALIDATOR
# ====================================================

validator = '''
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
'''

with open("Scripts/validate_kb.py", "w") as f:
    f.write(textwrap.dedent(validator))

# ====================================================
# EXPORTER
# ====================================================

exporter = '''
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
'''

with open("Scripts/export_json.py", "w") as f:
    f.write(textwrap.dedent(exporter))

print("✅ KB V3 generated successfully")
print(f"✅ Created {len(files)} KB documents")
print("✅ Azure schema generated")
print("✅ Validator generated")
print("✅ Exporter generated")