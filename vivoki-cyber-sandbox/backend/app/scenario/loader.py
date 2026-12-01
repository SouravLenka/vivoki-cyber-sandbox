"""Load the versioned incident scenario from JSON."""
import json
from pathlib import Path

SCENARIO_PATH = Path(__file__).parent / "data" / "scenario.json"
def load_scenario():
    return json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))

GROUND_TRUTH = {
 "F1":("true_positive","critical",["ISO 27001:2022 A.8.3","ISO 27001:2022 A.5.15","SOC 2 CC6.1","GDPR Article 32"],["Block public access on S3 bucket","Preserve logs and snapshot evidence before changes","Preserve relevant cloud audit trail and chain of custody","Revoke public bucket policy and validate private access"]),
 "F2":("true_positive","critical",["GDPR Article 33","GDPR Article 34","SOC 2 CC7.3","ISO 27001:2022 A.5.24","ISO 27001:2022 A.5.25","ISO 27001:2022 A.5.26"],["Preserve logs and snapshot evidence before changes","Escalate to DPO and Legal","Assess GDPR Article 33 72-hour notification clock","Enable bulk-download alerting and investigate scope","Preserve relevant cloud audit trail and chain of custody"]),
 "F3":("true_positive","high",["ISO 27001:2022 A.5.18","ISO 27001:2022 A.8.2","SOC 2 CC6.2","SOC 2 CC6.3"],["Disable and review former contractor IAM account","Preserve logs and snapshot evidence before changes","Perform overdue privileged access review"]),
 "F4":("true_positive","medium",["ISO 27001:2022 A.5.18","SOC 2 CC6.2"],["Perform overdue privileged access review"]),
 "F5":("true_positive","medium",["ISO 27001:2022 A.8.5","ISO 27001:2022 A.5.17","SOC 2 CC6.1"],["Rotate service account access key"]),
 "F6":("true_positive","high",["GDPR Article 33","GDPR Article 28"],["Escalate to DPO and Legal","Assess GDPR Article 33 72-hour notification clock"]),
 "F7":("true_positive","low",["ISO 27001:2022 A.6.3","ISO 27001:2022 A.5.7"],["Quarantine reported phishing email and verify click status"]),
 "F8":("false_positive","none",[],["Confirm decommissioned asset in CMDB and close false positive"]),
 "F9":("false_positive","none",[],["Document benign uptime-monitor IP allowlist"]),
 "F10":("informational","none",[],["No remediation; record informational status"])
}
