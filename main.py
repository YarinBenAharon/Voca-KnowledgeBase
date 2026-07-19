from pathlib import Path
import textwrap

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
]

for folder in folders:
    (ROOT / folder).mkdir(parents=True, exist_ok=True)

files = {

# ====================================================
# ARCHITECTURE
# ====================================================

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

"Architecture/responsibility_matrix.yaml": """
ownership:

  voca_ivr:
    responsible_for:
      - queue_logic
      - worker_selection
      - skill_evaluation

  freeswitch:
    responsible_for:
      - outbound_dialing
      - bridge_creation

  voca_sbc:
    responsible_for:
      - sip_transport
      - sip_routing
      - refer_processing

  customer_dr_sbc:
    responsible_for:
      - teams_connectivity
      - provider_connectivity

  microsoft_teams:
    responsible_for:
      - user_policies
      - forwarding_rules
      - permissions
""",

# ====================================================
# COMPONENTS
# ====================================================

"Components/voca_ivr.yaml": """
component: Voca IVR

responsible_for:
  - queue_logic
  - worker_selection
  - skill_evaluation
  - destination_selection

outputs:
  - X-DispatchDest

not_responsible_for:
  - sip_routing
  - teams_connectivity
""",

"Components/freeswitch.yaml": """
component: FreeSWITCH

responsible_for:
  - outbound_dialing
  - call_execution

inputs:
  - X-DispatchDest

not_responsible_for:
  - worker_selection
  - queue_decisions
""",

"Components/voca_sbc.yaml": """
component: Voca SBC

responsible_for:
  - sip_transport
  - sip_routing
  - refer_handling
  - message_manipulation
""",

"Components/customer_dr_sbc.yaml": """
component: Customer DR SBC

responsible_for:
  - teams_connectivity
  - provider_connectivity
  - outbound_routing
""",

"Components/microsoft_teams.yaml": """
component: Microsoft Teams

responsible_for:
  - user_policies
  - call_permissions
  - forwarding_rules
""",

"Components/worker_app.yaml": """
component: Worker App

special_behaviors:

  live_monitoring:
    auto_answer:
      from_name: BargeIn
""",

# ====================================================
# SCENARIOS
# ====================================================

"Scenarios/blind_transfer.yaml": """
scenario: Blind Transfer

business_goal:
  Transfer caller without consultation.

patterns:
  - REFER

success_indicators:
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
  - REFER with Replaces
  - NOTIFY SIP/2.0 200 OK
""",

"Scenarios/basic_queue.yaml": """
scenario: Basic Queue

headers:
  - X-DispatchDest
  - X-SendDNIS
  - X-MS-RoutingPolicies

call_legs:
  - customer_to_voca
  - voca_to_ivr
  - ivr_to_freeswitch
  - freeswitch_to_destination
""",

"Scenarios/skill_queue.yaml": """
scenario: Skill Queue

same_as_basic_queue: true

difference:
  worker_selected_by_skill_logic
""",

"Scenarios/live_monitoring.yaml": """
scenario: Live Monitoring

identifier:
  from_name: BargeIn

common_failures:
  - teams_blocks_anonymous_calls
  - incorrect_from_name
""",

"Scenarios/worker_app_outbound.yaml": """
scenario: Worker App Outbound

components_not_used:
  - voca_sbc
  - voca_ivr
  - freeswitch

caller_identity:
  agent_did
""",

"Scenarios/call_on_behalf_of_queue.yaml": """
scenario: Call On Behalf Of Queue

caller_identity:
  queue_did

requirements:
  - teams_route
  - sbc_manipulation_1
  - sbc_manipulation_2
  - sbc_manipulation_3
""",

# ====================================================
# SIP PATTERNS
# ====================================================

"SIP_Patterns/refer.yaml": """
pattern: REFER

meaning:
  Blind Transfer
""",

"SIP_Patterns/refer_replaces.yaml": """
pattern: REFER + Replaces

meaning:
  Attended Transfer
""",

"SIP_Patterns/queue_dispatch.yaml": """
pattern: X-DispatchDest

meaning:
  Queue Dispatch
""",

"SIP_Patterns/bargein.yaml": """
pattern: BargeIn

meaning:
  Live Monitoring
""",

# ====================================================
# HEADERS
# ====================================================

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

purpose:
  Disable Teams forwarding
""",

"Headers/X-Voca-CallID.yaml": """
header: X-Voca-CallID

purpose:
  Call correlation
""",

# ====================================================
# KNOWN ISSUES
# ====================================================

"Known_Issues/live_monitoring_not_answered.yaml": """
issue: Live Monitoring Not Answered

root_cause:
  Teams anonymous calls blocked

resolution:
  Disable anonymous call blocking
""",

"Known_Issues/queue_call_voicemail.yaml": """
issue: Queue Call Reached Voicemail

root_cause:
  Missing X-MS-RoutingPolicies

resolution:
  Verify SIP manipulation
""",

"Known_Issues/call_on_behalf_route_missing.yaml": """
issue: Call On Behalf Of Queue Fails

possible_causes:
  - Teams route missing
  - SBC manipulation missing
""",

# ====================================================
# DIAGNOSTIC BOUNDARIES
# ====================================================

"Diagnostic_Boundaries/worker_selection.yaml": """
question:
  Why was Worker A selected?

can_be_answered_from_sbc:
  false

investigate:
  IVR Logs
""",

"Diagnostic_Boundaries/monitor_mode.yaml": """
question:
  Listen Whisper or BargeIn?

can_be_answered_from_sbc:
  false

investigate:
  Application Logs
""",

"Diagnostic_Boundaries/teams_blocked_call.yaml": """
question:
  Call never reached SBC

can_be_answered_from_sbc:
  false

investigate:
  Microsoft Teams
""",

# ====================================================
# TROUBLESHOOTING RULES
# ====================================================

"Troubleshooting_Rules/transfer_success.yaml": """
rule:
  Transfer Success

conditions:
  - REFER present
  - NOTIFY SIP/2.0 200 OK

confidence:
  98
""",

"Troubleshooting_Rules/live_monitoring_failure.yaml": """
rule:
  Live Monitoring Auto Answer Failure

condition:
  From Name != BargeIn

conclusion:
  Worker App will not auto answer

confidence:
  95
""",

"Troubleshooting_Rules/no_sbc_logs.yaml": """
rule:
  No SBC Logs

condition:
  no_invite_found

conclusion:
  Investigate Teams

confidence:
  95
""",

# ====================================================
# PLAYBOOKS
# ====================================================

"Troubleshooting_Playbooks/agent_did_not_receive_queue_call.yaml": """
playbook:
  Agent Did Not Receive Queue Call

steps:
  - verify_customer_call_arrived
  - verify_ivr_processing
  - verify_dispatch_header
  - verify_freeswitch_call
  - verify_dr_sbc_invite
  - verify_teams_invite
""",

"Troubleshooting_Playbooks/live_monitoring_failed.yaml": """
playbook:
  Live Monitoring Failed

steps:
  - verify_invite_generated
  - verify_bargein_name
  - verify_teams_policy
  - verify_auto_answer
""",

# ====================================================
# INVESTIGATION TREES
# ====================================================

"Investigation_Trees/live_monitoring.yaml": """
symptom:
  Live Monitoring Failed

question:
  Invite Generated

yes:
  question:
    From Name BargeIn

  yes:
    investigate:
      Teams Policy

  no:
    root_cause:
      Incorrect Display Name

no:
  investigate:
    FreeSWITCH
""",

"Investigation_Trees/queue_call.yaml": """
symptom:
  Agent Did Not Receive Queue Call

question:
  Dispatch Created

yes:
  question:
    FreeSWITCH Dialed

  yes:
    investigate:
      DR SBC

  no:
    investigate:
      FreeSWITCH

no:
  investigate:
    IVR
""",

# ====================================================
# EXAMPLES
# ====================================================

"Examples/live_monitoring_example.yaml": """
scenario:
  Live Monitoring

known_good:

  from_name:
    BargeIn

  result:
    auto_answer
""",

"Examples/call_on_behalf_example.yaml": """
scenario:
  Call On Behalf Of Queue

known_good:

  request_uri:
    destination+queue

  result:
    queue_number_presented
""",

# ====================================================
# TEMPLATES
# ====================================================

"Templates/scenario_template.yaml": """
scenario:

business_goal:

components:

headers:

sip_patterns:

success_indicators:

common_failures:
""",

"Templates/issue_template.yaml": """
issue:

symptom:

root_cause:

evidence:

resolution:
""",

"Templates/playbook_template.yaml": """
playbook:

symptom:

steps:

escalation:

expected_result:
""",

"README.md": """
# Voca Knowledge Base

KB v2

Contents:

- Architecture
- Components
- Scenarios
- SIP Patterns
- Headers
- Known Issues
- Diagnostic Boundaries
- Troubleshooting Rules
- Playbooks
- Investigation Trees
- Examples
- Templates

Designed for Azure AI Search and Azure AI Foundry.
"""
}

for path, content in files.items():
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)

    with open(target, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).strip() + "\n")

print("✅ Voca Knowledge Base V2 generated successfully")
print(f"✅ Generated {len(files)} files")