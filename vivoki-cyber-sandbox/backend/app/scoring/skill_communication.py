"""Transparent checklist scoring for five stakeholder audiences."""
from .base import RuleResult, CriterionResult

CHECKS={
 "ciso":[("severity",["critical","high","severity"]),("priority",["top 3","top-three","priority","f1"]),("containment",["block public","public access","contain"]),("preservation",["preserve","snapshot","evidence","logs"])],
 "ceo":[("plain_language",["customer data","information","data exposure"]),("uncertainty",["investigating","not yet confirmed","unknown","cannot confirm"]),("no_false_reassurance",["next steps","update","timeline"]),("legal_dpo",["legal","dpo","privacy"]),("customer_decision",["customers","notify","notification"])],
 "auditor":[("professional_assurance",["review","investigating","assessment"]),("no_unverified_disclosure",["verified","confirmed","currently known"]),("followup_time",["monday","within","by ","update"]),("legal_route",["legal","dpo","formal notification"])],
 "itops":[("block_access",["block public","bucket policy","public access"]),("disable_account",["disable","contractor"]),("preserve_first",["preserve","snapshot","before"]),("specific_order",["first","then","before"])],
 "legal": [("timeline",["16:40","awareness","timeline","friday"]),("data_categories",["patient","health","export","personal data"]),("known_unknown",["known","unknown","not yet","scope"]),("notification",["article 33","72-hour","72 hour","24 hour"])]
}
AUDIENCES={"ciso":"CISO","ceo":"CEO","auditor":"Customer auditor","itops":"IT Operations lead","legal":"Legal / DPO"}
FORBIDDEN={"ceo":["guarantee no breach","no breach","definitely safe"],"auditor":["other customer","another customer","patient names","full export"],"legal":["we have confirmed no breach"]}

def score_communication(replies, ai_reviewer=None):
    per=[]; total=0; ai_total=0
    for key,checks in CHECKS.items():
        reply=replies.get(key,{})
        body=reply.get("body","") if reply.get("status")=="sent" else ""
        low=body.lower(); earned=0; rule_items=[]
        for name,terms in checks:
            ok=bool(body) and any(t in low for t in terms)
            pts=20/len(checks) if ok else 0; earned+=pts
            rule_items.append(RuleResult(f"communication.{key}.{name}",name.replace("_"," ").title(),pts,20/len(checks),"Required content found" if ok else "Required content missing"))
        forbidden=any(term in low for term in FORBIDDEN.get(key,[]))
        if forbidden: earned=max(0,earned-5)
        if body and (len(body.strip())<45 or len(body)>3500): earned=max(0,earned-2)
        ai=0
        if body and ai_reviewer:
            ai=ai_reviewer.review(key,body,AUDIENCES[key])*.30
        # Rule score contributes at least 70%; AI can contribute at most 30%.
        final=min(20,earned*.7+ai*.2) if ai_reviewer else earned
        total+=final; ai_total+=ai*.2
        per.append(CriterionResult(f"{AUDIENCES[key]} reply",final,20,rule_items+[RuleResult(f"communication.{key}.forbidden","Forbidden content check",0 if forbidden else 1,1,"Forbidden phrase found" if forbidden else "No configured forbidden phrase")]))
    return total, per, ai_total
