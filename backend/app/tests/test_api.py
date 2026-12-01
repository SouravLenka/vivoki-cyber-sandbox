def start(client):
    r=client.post('/api/v1/attempts',json={'name':'Test Candidate','email':'test@example.com'}); assert r.status_code==200
    return r.json()['attempt_id'],r.json()['attempt_token']
def test_attempt_and_scenario_hide_ground_truth(client):
    aid,token=start(client); s=client.get('/api/v1/scenario').json()
    assert len(s['findings'])==10 and 'true_classification' not in str(s)
    assert client.get(f'/api/v1/attempts/{aid}',headers={'X-Attempt-Token':token}).status_code==200
    assert client.get(f'/api/v1/attempts/{aid}').status_code==401

def test_idempotent_submit_and_results_gate(client):
    aid,token=start(client); h={'X-Attempt-Token':token}
    assert client.get(f'/api/v1/attempts/{aid}/results',headers=h).status_code==409
    first=client.post(f'/api/v1/attempts/{aid}/submit',headers=h); assert first.status_code==200
    second=client.post(f'/api/v1/attempts/{aid}/submit',headers=h); assert second.json()['overall_score']==first.json()['overall_score']
    assert client.put(f'/api/v1/attempts/{aid}/triage/F1',headers=h,json={'classification':'true_positive','severity':'critical'}).status_code==409

def test_evidence_view_and_triage_validation(client):
    aid,token=start(client); h={'X-Attempt-Token':token}
    assert client.post(f'/api/v1/attempts/{aid}/evidence/s3_bucket_policy/view',headers=h,json={'duration_seconds':12}).status_code==200
    assert client.put(f'/api/v1/attempts/{aid}/triage/F1',headers=h,json={'classification':'true_positive','severity':'critical','evidence_refs':['made-up']}).status_code==422
