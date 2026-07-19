from pathlib import Path
import textwrap

ROOT = Path(".")

folders = [
    "Architecture",
    "Components",
    "Scenarios",
    "SIP_Patterns",
    "Headers",
    "Troubleshooting_Rules",
    "Known_Issues",
    "Diagnostic_Boundaries",
]

for folder in folders:
    (ROOT / folder).mkdir(exist_ok=True)

files = {
    "Architecture/platform_overview.yaml": """
platform:
  customer_dr_sbc:
    purpose: Customer Edge SBC

  voca_sbc:
    purpose: SIP Signaling Bridge

  voca_ivr:
    purpose: Business Logic Engine

  freeswitch:
    purpose: Call Execution Engine

  worker_app:
    purpose: Agent Interface

  microsoft_teams:
    purpose: UC Platform
""",

    "Components/voca_ivr.yaml": """
component: Voca IVR

responsible_for:
  - queue_logic
  - worker_selection
  - skill_evaluation
  - destination_selection

not_responsible_for:
  - sip_routing
  - teams_connectivity
""",

    "Components/freeswitch.yaml": """
component: FreeSWITCH

responsible_for:
  - outbound_dialing
  - bridge_creation

not_responsible_for:
  - queue_decisions
  - worker_selection
""",

    "Components/voca_sbc.yaml": """
component: Voca SBC

responsible_for:
  - sip_routing
  - sip_transport
  - refer_handling
  - message_manipulation
""",

    "Scenarios/blind_transfer.yaml": """
scenario: Blind Transfer

business_goal:
  Transfer caller without consultation.

patterns:
  - REFER

success_indicators:
  - REFER
  - NOTIFY SIP/2.0 200 OK
""",

    "Scenarios/attended_transfer.yaml": """
scenario: Attended Transfer

business_goal:
  Transfer caller after consultation.

patterns:
  - reINVITE
  - REFER
  - Replaces

headers:
  - X-SendDNIS

success_indicators:
  - NOTIFY SIP/2.0 200 OK
""",

    "Scenarios/basic_queue.yaml": """
scenario: Basic Queue

call_legs:
  - customer_sbc_to_voca_sbc
  - voca_sbc_to_ivr
  - ivr_to_freeswitch
  - freeswitch_to_customer_sbc

headers:
  - X-SendDNIS
  - X-DispatchDest
  - X-MS-RoutingPolicies
  - X-Voca-CallID
""",

    "Scenarios/skill_queue.yaml": """
scenario: Skill Queue

architecture:
  same_as_basic_queue: true

difference:
  worker_selected_by_skill_logic
""",

    "Scenarios/live_monitoring.yaml": """
scenario: Live Monitoring

identifier:
  from_name: BargeIn

common_failures:
  - anonymous_calls_blocked
  - incorrect_from_name
""",

    "Scenarios/worker_app_outbound.yaml": """
scenario: Worker App Outbound

components_not_involved:
  - voca_sbc
  - voca_ivr
  - freeswitch

caller_id:
  agent_did
""",

    "Scenarios/call_on_behalf_of_queue.yaml": """
scenario: Call On Behalf Of Queue

caller_id:
  queue_number

requirements:
  - teams_route
  - sbc_manipulation_1
  - sbc_manipulation_2
  - sbc_manipulation_3
""",

    "Headers/X-SendDNIS.yaml": """
header: X-SendDNIS

purpose:
  Preserve caller identity

value:
  1
""",

    "Headers/X-DispatchDest.yaml": """
header: X-DispatchDest

purpose:
  Tell FreeSWITCH where to dial
""",

    "Headers/X-MS-RoutingPolicies.yaml": """
header: X-MS-RoutingPolicies

value:
  disable_forwarding

purpose:
  Prevent Teams forwarding
""",

    "Headers/X-Voca-CallID.yaml": """
header: X-Voca-CallID

purpose:
  Correlation and troubleshooting
""",

    "Known_Issues/live_monitoring_not_answered.yaml": """
issue:
  Live Monitoring Not Answered

root_cause:
  Teams anonymous calls blocked
""",

    "Known_Issues/queue_voicemail.yaml": """
issue:
  Queue Call Reaches Voicemail

root_cause:
  X-MS-RoutingPolicies missing
""",

    "Diagnostic_Boundaries/worker_selection.yaml": """
question:
  Why was Worker A selected?

can_be_answered_from_sbc:
  false

investigate:
  IVR logs
""",

    "Diagnostic_Boundaries/monitor_mode.yaml": """
question:
  Listen Whisper or BargeIn?

can_be_answered_from_sbc:
  false

investigate:
  Application logs
""",

    "README.md": """
# Voca Knowledge Base

Knowledge repository for:

- Transfers
- Queues
- Worker App
- Live Monitoring
- Troubleshooting

Designed for Azure AI Search and Azure AI Foundry.
"""
}

for path, content in files.items():
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)

    with open(target, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).strip() + "\n")

print("Voca Knowledge Base generated successfully.")