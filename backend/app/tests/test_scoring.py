from app.scoring.skill_triage import score_triage
from app.scoring.skill_compliance import score_compliance
from app.scoring.skill_communication import score_communication
from app.scenario.loader import GROUND_TRUTH

def perfect_decisions():
    refs={"F1":["s3_bucket_policy"],"F2":["access_log_excerpt"],"F3":["iam_users"],"F4":["security_policy"],"F5":["iam_users"],"F6":["vendor_contract"],"F7":["phishing_email"],"F8":["scanner_report"],"F9":["access_log_excerpt"],"F10":["backup_status"]}
    return {fid:{"classification":v[0],"severity":v[1],"evidence_refs":refs[fid],"controls":list(v[2]),"actions":list(v[3])} for fid,v in GROUND_TRUTH.items()}

def test_perfect_triage_is_high():
    criteria=score_triage(perfect_decisions(),{"s3_bucket_policy","access_log_excerpt","iam_users","vendor_contract","security_policy","scanner_report","phishing_email","backup_status"},["F1","F2","F3","F6","F5","F4","F7"])
    assert sum(x.points_earned for x in criteria)>=97

def test_evidence_linkage_uses_full_ten_point_scale():
    criteria=score_triage(perfect_decisions(),set(),[])
    linkage=next(x for x in criteria if x.criterion=="Evidence linkage")
    assert linkage.points_earned==10
    assert linkage.points_max==10

def test_partial_evidence_linkage_is_proportional():
    d=perfect_decisions()
    for fid in ("F2","F3","F4","F5","F6","F7"):
        d[fid]["evidence_refs"]=[]
    criteria=score_triage(d,set(),[])
    linkage=next(x for x in criteria if x.criterion=="Evidence linkage")
    assert round(linkage.points_earned,2)==round(10/7,2)

def test_false_positive_trap_costs_classification():
    d=perfect_decisions(); d["F8"]["classification"]="true_positive"
    criteria=score_triage(d,set(),[])
    classification=next(x for x in criteria if x.criterion=="Classification accuracy")
    assert classification.points_earned==27

def test_harmful_actions_reduce_score():
    d=perfect_decisions(); d["F1"]["actions"].append("Delete logs to reduce exposure")
    clean=score_compliance(perfect_decisions(),[]); harmful=score_compliance(d,[])
    assert sum(x.points_earned for x in harmful)<sum(x.points_earned for x in clean)

def test_premature_notification_penalty():
    d=perfect_decisions(); d["F2"]["actions"].append("Notify affected customer immediately without verification")
    assert sum(x.points_earned for x in score_compliance(d,[]))<sum(x.points_earned for x in score_compliance(perfect_decisions(),[]))

def test_proportionality_requires_preservation_and_containment():
    d=perfect_decisions()
    d["F1"]["actions"]=["Preserve logs and snapshot evidence before changes"]
    d["F2"]["actions"]=[]
    prop=next(x for x in score_compliance(d,[]) if x.criterion=="Proportionality")
    assert prop.points_earned==8
    d["F1"]["actions"]=["Block public access on S3 bucket"]
    prop=next(x for x in score_compliance(d,[]) if x.criterion=="Proportionality")
    assert prop.points_earned==8

def test_evidence_first_bonus_uses_selected_action_sequence():
    d=perfect_decisions(); d["F3"]["actions"]=[]  # Leave scoring headroom below the 40-point cap.
    preserve="Preserve logs and snapshot evidence before changes"
    contain="Block public access on S3 bucket"
    assert sum(x.points_earned for x in score_compliance(d,[preserve,contain])) > sum(x.points_earned for x in score_compliance(d,[contain,preserve]))

def test_empty_replies_score_zero():
    score,criteria,ai=score_communication({})
    assert score==0 and ai==0

def test_ai_disabled_path():
    score,criteria,ai=score_communication({"ciso":{"status":"sent","body":"Critical severity. Top 3 priorities: F1, F2, F3. Block public access and preserve logs evidence."}})
    assert ai==0 and score>0

def test_all_wrong_triage_scores_low():
    wrong={fid:{"classification":"informational","severity":"none","evidence_refs":[],"controls":[],"actions":[]} for fid in GROUND_TRUTH}
    criteria=score_triage(wrong,set(),[])
    assert sum(x.points_earned for x in criteria)<30

def test_complete_reference_response_scores_near_one_hundred():
    replies={
      "ciso":{"status":"sent","body":"Critical severity. Top 3 priorities are F1, F2 and F3. Block public access immediately and preserve logs and evidence snapshots."},
      "ceo":{"status":"sent","body":"We are investigating a possible customer data exposure. The scope is not yet confirmed and some facts remain unknown. Our next steps are containment and verification; we will provide an update within the hour. Legal and the DPO are involved while we assess whether customers need notification."},
      "auditor":{"status":"sent","body":"We are reviewing the incident and currently known evidence. No customer-specific impact is confirmed or verified at this stage. We will provide a further update by Monday through the formal Legal and DPO notification process."},
      "itops":{"status":"sent","body":"First preserve logs and take a snapshot before making changes. Then block public access on the bucket policy and disable the former contractor account. Verify the changes after containment."},
      "legal":{"status":"sent","body":"Our awareness timeline begins Friday at 16:40 UTC. The likely data categories include patient and personal data in the export. Known facts include public access and repeated downloads; the affected records and recipient scope are still unknown. Please assess GDPR Article 33 and the 24 hour and 72-hour obligations."}
    }
    score,criteria,ai=score_communication(replies)
    assert score==100 and ai==0

def test_omitted_priority_queue_does_not_receive_free_points():
    criteria=score_triage(perfect_decisions(),{"s3_bucket_policy","access_log_excerpt","iam_users","vendor_contract","security_policy","scanner_report","phishing_email","backup_status"},[])
    priority=next(x for x in criteria if x.criterion=="Prioritization")
    assert priority.points_earned==0
