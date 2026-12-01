"""Orchestrates deterministic scoring and persistence."""
import json
from ..models.entities import EvidenceView,TriageDecision,PriorityRanking,MessageReply,SkillScore,AssessmentResult,ActionLog,now
from .skill_triage import score_triage
from .skill_compliance import score_compliance
from .skill_communication import score_communication
from .recommendations import build_feedback
from .ai_reviewer import AnthropicReviewer,NoOpReviewer
from ..config import settings

def calculate(db, attempt):
    decisions={d.finding_id:{"classification":d.classification,"severity":d.severity,"evidence_refs":json.loads(d.evidence_refs),"controls":json.loads(d.controls),"actions":json.loads(d.actions)} for d in db.query(TriageDecision).filter_by(attempt_id=attempt.id).all()}
    opened={v.file_id for v in db.query(EvidenceView).filter_by(attempt_id=attempt.id).all()}
    ranking_row=db.query(PriorityRanking).filter_by(attempt_id=attempt.id).first()
    ranking=json.loads(ranking_row.ranking) if ranking_row else []
    action_sequence=[]
    for log in db.query(ActionLog).filter_by(attempt_id=attempt.id).order_by(ActionLog.created_at).all():
        try:
            event_payload=json.loads(log.payload)
            action_sequence += event_payload.get("actions",[]) + event_payload.get("after",{}).get("actions",[])
        except Exception: pass
    replies={r.message_key:{"body":r.body,"status":r.status} for r in db.query(MessageReply).filter_by(attempt_id=attempt.id).all()}
    reviewer=AnthropicReviewer(settings.anthropic_api_key) if settings.anthropic_api_key else None
    c1=score_triage(decisions,opened,ranking)
    c2=score_compliance(decisions,action_sequence)
    s1=sum(c.points_earned for c in c1); s2=sum(c.points_earned for c in c2)
    s3,c3,ai_contribution=score_communication(replies,reviewer)
    overall=round(.35*s1+.35*s2+.30*s3,2)
    band="Exemplary" if overall>=85 else "Proficient" if overall>=70 else "Developing" if overall>=50 else "Needs Improvement"
    all_criteria=c1+c2+c3
    strengths,weaknesses,recommendations=build_feedback(all_criteria)
    for key,score,criteria in [("evidence_triage",s1,c1),("compliance_remediation",s2,c2),("stakeholder_communication",s3,c3)]:
        db.add(SkillScore(attempt_id=attempt.id,skill_key=key,score=round(score,2),breakdown=json.dumps([c.as_dict() for c in criteria]),feedback=json.dumps([])))
    result=AssessmentResult(attempt_id=attempt.id,overall_score=overall,band=band,strengths=json.dumps(strengths),weaknesses=json.dumps(weaknesses),recommendations=json.dumps(recommendations),ai_assisted=bool(reviewer))
    db.add(result); db.flush()
    return {"overall_score":overall,"band":band,"skills":{"evidence_triage":{"score":round(s1,2),"weight":.35,"breakdown":[c.as_dict() for c in c1]},"compliance_remediation":{"score":round(s2,2),"weight":.35,"breakdown":[c.as_dict() for c in c2]},"stakeholder_communication":{"score":round(s3,2),"weight":.30,"ai_assisted":bool(reviewer),"ai_contribution":round(ai_contribution,2),"breakdown":[c.as_dict() for c in c3]}},"strengths":strengths,"weaknesses":weaknesses,"recommendations":recommendations,"ai_assisted":bool(reviewer)}
