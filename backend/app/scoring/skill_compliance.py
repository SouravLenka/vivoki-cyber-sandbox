"""Control mapping, action selection, regulatory judgment and proportionality."""
from .base import RuleResult, CriterionResult
from ..scenario.loader import GROUND_TRUTH

HARMFUL={"Notify affected customer immediately without verification","Delete logs to reduce exposure","Ignore until Monday audit","Force-reset all company passwords","Shut down production exports service","Notify regulator immediately without DPO/legal assessment"}
PRESERVE="Preserve logs and snapshot evidence before changes"
CONTAINMENT={"Block public access on S3 bucket","Revoke public bucket policy and validate private access"}

def score_compliance(decisions, action_sequence):
    mapping=0; action=0; rules=[]; tp=[k for k,v in GROUND_TRUTH.items() if v[0]=="true_positive"]
    for fid,(truth,sev,correct,acceptable) in GROUND_TRUTH.items():
        d=decisions.get(fid,{})
        selected=set(d.get("controls",[])); expected=set(correct)
        if expected:
            p=len(selected&expected)/len(selected) if selected else 0
            r=len(selected&expected)/len(expected) if expected else 0
            f1=2*p*r/(p+r) if p+r else 0
            wrong=sum(1 for x in selected if x.startswith("HIPAA") or x in {"ISO 27001 A.8.16","SOC 2 CC5.2","GDPR Article 5"})
            mapping+=max(0,35/len(tp)*f1-min(2,wrong*.5))
        chosen=set(d.get("actions",[]))
        if truth=="true_positive":
            good=len(chosen&set(acceptable)); bad=len(chosen&HARMFUL)
            pts=min(40/len(tp),good*(40/len(tp)/max(1,min(3,len(acceptable))))) - bad*2
            action+=max(0,pts)
        rules.append(RuleResult(f"controls.{fid}",f"{fid} control mapping",round((35/len(tp))*(len(selected&expected)/len(expected) if expected else 0),2),35/len(tp),f"{len(selected&expected)} correct of {len(expected)} expected"))
    all_actions={a for d in decisions.values() for a in d.get("actions",[])}
    reg=15*(int("Escalate to DPO and Legal" in all_actions)+int("Assess GDPR Article 33 72-hour notification clock" in all_actions))/2
    for fid in ("F8","F9"):
        d=decisions.get(fid,{})
        if d.get("classification")=="true_positive": reg=max(0,reg-2.5)
    harmful_count=len(all_actions&HARMFUL)
    # F1 and F2 describe the same public-bucket incident: both evidence preservation
    # and containment must be selected across these critical decisions.
    critical_actions=set()
    for fid in ("F1","F2"):
        critical_actions.update(decisions.get(fid,{}).get("actions",[]))
    has_preservation=PRESERVE in critical_actions
    has_containment=bool(critical_actions&CONTAINMENT)
    under=int(not has_preservation)+int(not has_containment)
    prop=max(0,10-harmful_count*2-under*2)
    seq=action
    seq_order=[x for x in action_sequence if x in {PRESERVE,*CONTAINMENT}]
    if seq_order and seq_order[0]==PRESERVE: seq=min(40,seq+2)
    criteria=[
        CriterionResult("Control mapping",min(35,mapping),35,[RuleResult("controls.f1","Control mapping F1 score",min(35,mapping),35,"Per-finding precision/recall F1; distractors penalized")]),
        CriterionResult("Action selection",min(40,seq),40,[RuleResult("actions.acceptable","Acceptable actions and harmful-action penalties",min(40,seq),40,f"{harmful_count} harmful actions selected; final-state evidence-first sequence considered")]),
        CriterionResult("Regulatory judgment",min(15,reg),15,[RuleResult("regulatory.clock","DPO/legal escalation and GDPR clock assessment",min(15,reg),15,"Both required actions contribute equally")]),
        CriterionResult("Proportionality",prop,10,[RuleResult("proportionality.scope","Avoid over- and under-reaction",prop,10,f"Harmful actions: {harmful_count}; missing preservation: {not has_preservation}; missing containment: {not has_containment}")])
    ]
    return criteria
