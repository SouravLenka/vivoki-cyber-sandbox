"""Gap-driven feedback generation."""
def build_feedback(criteria):
    strengths=[]; weaknesses=[]; recommendations=[]
    for c in criteria:
        pct=c.percent
        if pct>=80: strengths.append(c.criterion)
        if pct<60:
            weaknesses.append(c.criterion)
            lookup={"Evidence coverage":"Open and correlate the S3 policy, access logs, IAM inventory and vendor DPA before deciding.","Classification accuracy":"Distinguish confirmed exposure indicators from benign noise and informational health checks.","Severity accuracy":"Use the incident severity definitions and distinguish active exposure from attempted phishing.","Prioritization":"Rank the public bucket and external downloads first; keep F1 at the top of the queue.","Evidence linkage":"Attach the specific source files that substantiate each finding.","Control mapping":"Map each finding to the controls that directly address the risk rather than selecting broad distractors.","Action selection":"Preserve logs before containment changes, then block public access and disable risky identities.","Regulatory judgment":"Escalate to the DPO and Legal and assess the GDPR Article 33 clock promptly.","Proportionality":"Avoid blanket password resets or production shutdowns; focus on evidenced risks.","CISO reply":"Give the CISO severity, ordered priorities, immediate containment and evidence-preservation status.","CEO reply":"Use plain language, state uncertainty, give next steps and involve Legal / DPO.","Customer auditor reply":"Avoid unverified details and commit to a timed update through the formal Legal / DPO process.","IT Operations lead reply":"Give ordered technical instructions and preserve evidence before modifying systems.","Legal / DPO reply":"Provide the awareness time, factual timeline, likely data categories and explicit unknowns."}
            recommendations.append(lookup.get(c.criterion,f"Improve {c.criterion.lower()} with a more complete, evidence-backed response."))
    return strengths,weaknesses,recommendations
