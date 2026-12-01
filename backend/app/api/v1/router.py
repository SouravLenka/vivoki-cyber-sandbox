"""Versioned API routes for the assessment sandbox."""
import json,secrets,logging
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException,Header
from sqlalchemy.orm import Session
from ...database import get_db
from ...models.entities import User,Attempt,EvidenceView,TriageDecision,PriorityRanking,InboxMessage,MessageReply,ActionLog,AssessmentResult,SkillScore,now
from ...schemas.api import AttemptCreate,TriageUpdate,PriorityUpdate,ReplyUpdate,EventUpdate,EvidenceViewUpdate
from ...scenario.loader import load_scenario
from ...scoring.engine import calculate

router=APIRouter(); log=logging.getLogger("vivoki.api")
MESSAGE_DATA={
 "ciso":{"from":"Dana Rossi","role":"CISO","subject":"INC-2041 — status and immediate priorities","body":"Please send a concise technical status and your top three priorities within the hour. Include severity, immediate containment and how evidence is being preserved."},
 "ceo":{"from":"Marcus Hale","role":"CEO","subject":"Customer impact — what do we know?","body":"Are we in trouble? Do we need to tell customers? Please explain what is known, what is not yet confirmed and what happens next."},
 "auditor":{"from":"Priya Nair","role":"Customer auditor · Orion Health","subject":"Monday audit: possible customer data exposure","body":"Can you confirm whether Orion Health data was affected? We need assurance before Monday. Please avoid sharing details that are not verified."},
 "itops":{"from":"Tom Becker","role":"IT Operations lead","subject":"Actions we can take now","body":"Tell us exactly which changes to make right now and in what order. We can update the bucket policy and IAM accounts."},
 "legal":{"from":"Elena Voss","role":"Legal / DPO","subject":"Facts needed for GDPR Article 33 assessment","body":"Please provide the factual timeline, likely data categories, what is known versus unknown, and the awareness timestamp."}}

def authorized(attempt_id:int, x_attempt_token:str|None, db:Session):
    a=db.get(Attempt,attempt_id)
    if not a: raise HTTPException(404,"Attempt not found")
    if not x_attempt_token or not secrets.compare_digest(a.attempt_token,x_attempt_token): raise HTTPException(401,"Valid X-Attempt-Token required")
    return a

def writable(a):
    if a.status!="in_progress": raise HTTPException(409,"Submitted attempts are read-only")

def log_event(db,aid,event,payload):
    db.add(ActionLog(attempt_id=aid,event_type=event,payload=json.dumps(payload,default=str))); db.commit()

def unlock(db,a,key):
    row=db.query(InboxMessage).filter_by(attempt_id=a.id,message_key=key).first()
    if row and row.unlocked_at is None:
        row.unlocked_at=now(); db.commit()
        log_event(db,a.id,"message_unlocked",{"message_key":key})

@router.post("/attempts")
def create_attempt(payload:AttemptCreate,db:Session=Depends(get_db)):
    user=db.query(User).filter_by(email=payload.email.lower()).first()
    if not user: user=User(name=payload.name.strip(),email=payload.email.lower()); db.add(user); db.flush()
    token=secrets.token_urlsafe(32); a=Attempt(user_id=user.id,attempt_token=token); db.add(a); db.flush()
    for key in MESSAGE_DATA: db.add(InboxMessage(attempt_id=a.id,message_key=key,unlocked_at=now() if key in ("ciso","ceo") else None))
    db.commit(); log_event(db,a.id,"attempt_started",{"scenario":"INC-2041"})
    return {"attempt_id":a.id,"attempt_token":token,"status":a.status}

@router.get("/scenario")
def scenario(db:Session=Depends(get_db)):
    s=load_scenario()
    return {k:s[k] for k in ("company","incident_id","title","briefing","evidence","findings","controls","actions")}

@router.get("/attempts/{attempt_id}")
def get_attempt(attempt_id:int,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); s=load_scenario()
    decisions=db.query(TriageDecision).filter_by(attempt_id=a.id).all()
    msgs=db.query(InboxMessage).filter_by(attempt_id=a.id).all()
    views=db.query(EvidenceView).filter_by(attempt_id=a.id).all()
    ranking=db.query(PriorityRanking).filter_by(attempt_id=a.id).first()
    activity=db.query(ActionLog).filter_by(attempt_id=a.id).order_by(ActionLog.created_at.desc()).limit(12).all()
    return {"id":a.id,"status":a.status,"started_at":a.started_at,"submitted_at":a.submitted_at,"time_spent_seconds":a.time_spent_seconds,"activity":[{"event_type":x.event_type,"payload":json.loads(x.payload),"created_at":x.created_at} for x in activity],"decisions":{d.finding_id:{"classification":d.classification,"severity":d.severity,"evidence_refs":json.loads(d.evidence_refs),"controls":json.loads(d.controls),"actions":json.loads(d.actions),"notes":d.notes} for d in decisions},"unlocked_messages":[m.message_key for m in msgs if m.unlocked_at],"unread_count":sum(1 for m in msgs if m.unlocked_at and not m.read_at),"opened_evidence":list({v.file_id for v in views}),"priority":json.loads(ranking.ranking) if ranking else []}

@router.get("/evidence/{file_id}")
def evidence(file_id:str):
    s=load_scenario(); item=next((x for x in s["evidence"] if x["id"]==file_id),None)
    if not item: raise HTTPException(404,"Evidence file not found")
    return item

@router.post("/attempts/{attempt_id}/evidence/{file_id}/view")
def view_evidence(attempt_id:int,file_id:str,payload:EvidenceViewUpdate,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a)
    if not any(x["id"]==file_id for x in load_scenario()["evidence"]): raise HTTPException(404,"Evidence file not found")
    db.add(EvidenceView(attempt_id=a.id,file_id=file_id,duration_seconds=payload.duration_seconds)); db.commit(); log_event(db,a.id,"evidence_opened",{"file_id":file_id,"duration_seconds":payload.duration_seconds})
    if file_id=="s3_bucket_policy": unlock(db,a,"auditor")
    if file_id=="vendor_contract": unlock(db,a,"legal")
    if file_id=="iam_users": unlock(db,a,"itops")
    return {"saved":True}

@router.put("/attempts/{attempt_id}/triage/{finding_id}")
def update_triage(attempt_id:int,finding_id:str,payload:TriageUpdate,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a)
    s=load_scenario(); finding=next((f for f in s["findings"] if f["id"]==finding_id),None)
    if not finding: raise HTTPException(404,"Finding not found")
    valid_files={x["id"] for x in s["evidence"]}; valid_controls=set(s["controls"]); valid_actions=set(s["actions"])
    if not set(payload.evidence_refs)<=valid_files or not set(payload.controls)<=valid_controls or not set(payload.actions)<=valid_actions: raise HTTPException(422,"Unknown evidence, control or action selected")
    d=db.query(TriageDecision).filter_by(attempt_id=a.id,finding_id=finding_id).first()
    before={"classification":d.classification,"severity":d.severity} if d else None
    if not d: d=TriageDecision(attempt_id=a.id,finding_id=finding_id); db.add(d)
    d.classification=payload.classification; d.severity=payload.severity; d.evidence_refs=json.dumps(payload.evidence_refs); d.controls=json.dumps(payload.controls); d.actions=json.dumps(payload.actions); d.notes=payload.notes
    db.commit(); log_event(db,a.id,"triage_saved",{"finding_id":finding_id,"before":before,"after":payload.model_dump()})
    if finding_id in ("F1","F2"): unlock(db,a,"itops")
    if finding_id=="F6": unlock(db,a,"legal")
    return {"saved":True,"finding_id":finding_id}

@router.put("/attempts/{attempt_id}/priority")
def update_priority(attempt_id:int,payload:PriorityUpdate,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a)
    allowed={x["id"] for x in load_scenario()["findings"]}
    if len(payload.ranking)!=len(set(payload.ranking)) or not set(payload.ranking)<=allowed: raise HTTPException(422,"Ranking contains duplicate or unknown findings")
    row=db.query(PriorityRanking).filter_by(attempt_id=a.id).first()
    if not row: row=PriorityRanking(attempt_id=a.id); db.add(row)
    row.ranking=json.dumps(payload.ranking); db.commit(); log_event(db,a.id,"priority_updated",{"ranking":payload.ranking}); return {"saved":True}

@router.get("/attempts/{attempt_id}/inbox")
def inbox(attempt_id:int,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); rows=db.query(InboxMessage).filter_by(attempt_id=a.id).all()
    replies={r.message_key:r for r in db.query(MessageReply).filter_by(attempt_id=a.id).all()}
    return [{"key":m.message_key,**MESSAGE_DATA[m.message_key],"unlocked":bool(m.unlocked_at),"read":bool(m.read_at),"unlocked_at":m.unlocked_at,"reply":{"subject":replies[m.message_key].subject,"body":replies[m.message_key].body,"status":replies[m.message_key].status,"edit_count":replies[m.message_key].edit_count} if m.message_key in replies else None} for m in rows if m.unlocked_at]

@router.post("/attempts/{attempt_id}/inbox/{key}/read")
def read_message(attempt_id:int,key:str,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); m=db.query(InboxMessage).filter_by(attempt_id=a.id,message_key=key).first()
    if not m or not m.unlocked_at: raise HTTPException(404,"Message not available")
    if not m.read_at: m.read_at=now(); db.commit(); log_event(db,a.id,"message_read",{"message_key":key})
    return {"read":True}

@router.put("/attempts/{attempt_id}/inbox/{key}/reply")
def save_reply(attempt_id:int,key:str,payload:ReplyUpdate,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a)
    if key not in MESSAGE_DATA: raise HTTPException(404,"Message not found")
    m=db.query(InboxMessage).filter_by(attempt_id=a.id,message_key=key).first()
    if not m or not m.unlocked_at: raise HTTPException(404,"Message not available")
    r=db.query(MessageReply).filter_by(attempt_id=a.id,message_key=key).first()
    if not r: r=MessageReply(attempt_id=a.id,message_key=key); db.add(r)
    if r.status=="sent": raise HTTPException(409,"Reply already sent")
    r.subject=payload.subject; r.body=payload.body; r.edit_count+=1; db.commit(); log_event(db,a.id,"reply_draft_saved",{"message_key":key,"length":len(payload.body)})
    return {"saved":True,"edit_count":r.edit_count}

@router.post("/attempts/{attempt_id}/inbox/{key}/reply/send")
def send_reply(attempt_id:int,key:str,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a); r=db.query(MessageReply).filter_by(attempt_id=a.id,message_key=key).first()
    if not r or not r.body.strip(): raise HTTPException(422,"Write and save a reply before sending")
    if r.status=="sent": return {"sent":True,"idempotent":True}
    r.status="sent"; r.sent_at=now(); db.commit(); log_event(db,a.id,"reply_sent",{"message_key":key}); return {"sent":True}

@router.post("/attempts/{attempt_id}/events")
def event(attempt_id:int,payload:EventUpdate,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); writable(a); log_event(db,a.id,payload.event_type,payload.payload); return {"saved":True}

@router.post("/attempts/{attempt_id}/submit")
def submit(attempt_id:int,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db)
    existing=db.query(AssessmentResult).filter_by(attempt_id=a.id).first()
    if existing: return results_payload(db,a,existing)
    writable(a); a.status="submitted"; a.submitted_at=now(); a.time_spent_seconds=max(0,int((a.submitted_at.replace(tzinfo=None)-a.started_at.replace(tzinfo=None)).total_seconds())); data=calculate(db,a); db.commit(); log_event(db,a.id,"assessment_submitted",{"overall_score":data["overall_score"]}); return data

def results_payload(db,a,r):
    scores=db.query(SkillScore).filter_by(attempt_id=a.id).all()
    return {"overall_score":r.overall_score,"band":r.band,"strengths":json.loads(r.strengths),"weaknesses":json.loads(r.weaknesses),"recommendations":json.loads(r.recommendations),"ai_assisted":r.ai_assisted,"skills":{s.skill_key:{"score":s.score,"breakdown":json.loads(s.breakdown)} for s in scores}}

@router.get("/attempts/{attempt_id}/results")
def get_results(attempt_id:int,x_attempt_token:str|None=Header(default=None),db:Session=Depends(get_db)):
    a=authorized(attempt_id,x_attempt_token,db); r=db.query(AssessmentResult).filter_by(attempt_id=a.id).first()
    if not r: raise HTTPException(409,"Results are available only after submission")
    payload=results_payload(db,a,r); truth=load_scenario()["findings"]
    # Reveal comparison only after submit.
    from ...scenario.loader import GROUND_TRUTH
    payload["comparison"]=[{"finding_id":f["id"],"title":f["title"],"candidate":next(({"classification":d.classification,"severity":d.severity,"controls":json.loads(d.controls)} for d in db.query(TriageDecision).filter_by(attempt_id=a.id,finding_id=f["id"])),None),"correct":{"classification":GROUND_TRUTH[f["id"]][0],"severity":GROUND_TRUTH[f["id"]][1],"controls":GROUND_TRUTH[f["id"]][2]}} for f in truth]
    payload["timeline"]=[{"event_type":l.event_type,"payload":json.loads(l.payload),"created_at":l.created_at} for l in db.query(ActionLog).filter_by(attempt_id=a.id).order_by(ActionLog.created_at).all()]
    return payload
