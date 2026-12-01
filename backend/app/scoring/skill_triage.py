"""Evidence coverage, classification, severity, priority and evidence linkage."""
from .base import RuleResult, CriterionResult
from ..scenario.loader import GROUND_TRUTH, load_scenario

CRITICAL_FILES={"s3_bucket_policy":4,"access_log_excerpt":4,"iam_users":4,"vendor_contract":4,"security_policy":1,"scanner_report":1,"phishing_email":1,"backup_status":1}
SEV_ORDER=["none","low","medium","high","critical"]

def score_triage(decisions, opened_files, ranking):
    rules=[]; criteria=[]
    cov=sum(v for k,v in CRITICAL_FILES.items() if k in opened_files)
    criteria.append(CriterionResult("Evidence coverage",min(20,cov),20,[RuleResult("evidence.coverage","Opened critical and supporting evidence files",min(20,cov),20,f"{len(opened_files)} distinct files opened")]))
    class_pts=0; sev_pts=0; link_pts=0
    scenario_findings={f["id"]:set(f["evidence_refs"]) for f in load_scenario()["findings"]}
    true_positives=[fid for fid,(truth,_,_,_) in GROUND_TRUTH.items() if truth=="true_positive"]
    link_per_finding=10/len(true_positives)
    for fid,(truth,sev,controls,actions) in GROUND_TRUTH.items():
        d=decisions.get(fid,{})
        cls=d.get("classification","informational")
        cp=3 if cls==truth else 0
        class_pts+=cp
        rules.append(RuleResult(f"classification.{fid}",f"{fid} classification",cp,3,f"Expected {truth}; selected {cls}"))
        chosen=d.get("severity","none")
        if chosen==sev: sp=2.5
        elif chosen in SEV_ORDER and sev in SEV_ORDER and abs(SEV_ORDER.index(chosen)-SEV_ORDER.index(sev))==1: sp=1
        else: sp=0
        sev_pts+=sp
        if truth=="true_positive":
            ev=set(d.get("evidence_refs",[])); valid=scenario_findings[fid]
            ep=link_per_finding if ev.intersection(valid) and ev.issubset(valid) else 0
            link_pts+=ep
            rules.append(RuleResult(f"evidence.link.{fid}",f"{fid} evidence linkage",ep,link_per_finding,"Relevant evidence attached" if ep else "Missing or irrelevant supporting evidence"))
    criteria.append(CriterionResult("Classification accuracy",class_pts,30,[r for r in rules if r.rule_id.startswith("classification.")]))
    criteria.append(CriterionResult("Severity accuracy",sev_pts,25,[RuleResult("severity.aggregate","Exact or adjacent severity match",sev_pts,25,"2.5 exact; 1 adjacent; 0 otherwise")]))
    truth_order=["F1","F2","F3","F6","F5","F4","F7"]
    candidate_default=["F1","F2","F3","F4","F5","F6","F7"]
    ranked=[x for x in ranking if x in truth_order]
    ranked += [x for x in candidate_default if x not in ranked]
    n=len(truth_order); d2=sum((ranked.index(x)-truth_order.index(x))**2 for x in truth_order)
    similarity=max(0,1-(6*d2/(n*(n*n-1))))
    priority=15*similarity if ranking else 0
    if ranked[0]!="F1": priority=min(priority,10)
    criteria.append(CriterionResult("Prioritization",priority,15,[RuleResult("priority.spearman","Priority order similarity with F1-first guard",priority,15,f"Candidate order: {', '.join(ranked)}")]))
    criteria.append(CriterionResult("Evidence linkage",min(10,link_pts),10,[r for r in rules if r.rule_id.startswith("evidence.link.")]))
    return criteria
