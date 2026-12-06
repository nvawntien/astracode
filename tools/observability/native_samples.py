"""Validate source exposition separately from an exact, fresh scrape-limit cause.

Prometheus v3.16.0 scrape/target.go defines errSampleLimit with the exact text
below; scrape/scrape.go propagates it to Target.Report/lastError. Offline doubles
exercise this verifier, while real pinned execution remains a separate gate.
"""
import datetime,json,time
from pathlib import Path
from native_sources import source_health
LABELS=dict(job='applications',service='auth-service',instance='auth-service.astracode-app.svc:9400')
SELECTOR='{'+','.join(k+'="'+v+'"' for k,v in LABELS.items())+'}'
URL='http://auth-service.astracode-app.svc:9400/metrics'
SAMPLE_LIMIT_ERROR='sample limit exceeded'

def stamp(value):
    return datetime.datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()

def target(f):
    value=f.http('prometheus','/api/v1/targets?state=active')
    assert value['status']=='success','Prometheus target API success required'
    matches=[row for row in value['data']['activeTargets'] if row.get('labels',{}).get('job')=='applications' and row.get('labels',{}).get('service')=='auth-service']
    assert len(matches)==1,'Exact single original Auth target required'
    row=matches[0]
    assert row['labels']==LABELS and row['scrapePool']=='applications' and row['scrapeUrl']==URL,'Wrong Prometheus target identity'
    return row

def source(f,startup,expected):
    row=source_health(f.c,modes=('auth-service',),expected_samples=expected)['auth-service']
    original=startup['modes']['auth-service']
    assert row['uid']==original['pod_uid'] and row['node']==original['node'] and row['container_id']==original['container_id'],'Auth source replaced'
    assert row['image']==original['image']['userSpecifiedImage']==startup['image'] and row['restarts']==original['container']['restartCount']==0,'Auth source image/restart differs'
    probe=row['probe'];assert probe['metrics_service']=='auth-service','Wrong probe identity'
    assert [e['endpoint'] for e in probe['endpoints']]==['health','metrics']
    health,metric=probe['endpoints']
    assert health['http_status']==metric['http_status']==200 and not health.get('error_category') and not metric.get('error_category'),'Source endpoint failed'
    assert metric['valid_exposition'] and metric['required_families'] and metric['identity_verified'],'Valid complete production exposition required'
    assert metric['fixture_sample_count']==metric['unique_slots']==expected,'Exact unique synthetic samples required'
    return row

def control(f,samples):
    value=f.source('auth-service',Samples=samples,Burst=1,FailObservations=False)
    assert value['service']=='auth-service' and value['samples']==samples and value['burst']==1 and value['failed_observations'] is False,'Actual workload control readback required'
    return dict(readback=value,completed_at_utc=time.time(),completed_monotonic=time.monotonic())

def scrape(f,row,expected):
    rows=f.prom('up'+SELECTOR)
    assert len(rows)==1 and rows[0]['metric']==dict(LABELS,__name__='up'),'Exact up target required'
    if float(rows[0]['value'][1])!=expected:return False
    times=f.prom('timestamp(up'+SELECTOR+')')
    assert len(times)==1 and times[0]['metric']==LABELS,'Exact up timestamp target required'
    if float(times[0]['value'][1])+.001<stamp(row['lastScrape']):return False
    assert not f.prom('astra_fixture_sample'+SELECTOR),'Rejected synthetic samples must not be accepted'
    return dict(up=rows[0],sample_timestamp=times[0],synthetic_samples=[])

def verify_sample_limit(f,startup,evidence):
    evidence['source_baseline']=source(f,startup,0)
    baseline=target(f);evidence['target_baseline']=baseline
    baseline_time=stamp(baseline['lastScrape'])
    assert time.time()-70<=baseline_time<=time.time(),'Fresh baseline scrape required'
    assert baseline['health']=='up' and baseline['lastError']=='','Successful baseline scrape required'
    assert scrape(f,baseline,1),'Actual successful baseline up required'
    evidence['oversized_control']=control(f,3100)
    evidence['source_oversized']=source(f,startup,3100)
    after=max(baseline_time,evidence['oversized_control']['completed_at_utc'])
    def rejected():
        row=target(f);evidence['target_rejection_observed']=row
        observed_at=stamp(row['lastScrape'])
        assert observed_at<=time.time(),'Future scrape timestamp refused'
        if observed_at<=after:return False
        if row['health']=='up':return False
        assert row['health']=='down' and row['lastError']==SAMPLE_LIMIT_ERROR,('Wrong scrape failure cause',row['lastError'])
        observed=scrape(f,row,0)
        if not observed:return False
        evidence['rejection']=dict(target=row,query=observed);return True
    f.wait(rejected,'fresh exact 3000-sample limit rejection',70)
    evidence['reset_control']=control(f,0)
    evidence['source_reset']=source(f,startup,0)
    after=max(stamp(evidence['rejection']['target']['lastScrape']),evidence['reset_control']['completed_at_utc'])
    def recovered():
        row=target(f);evidence['target_recovery_observed']=row
        observed_at=stamp(row['lastScrape'])
        assert observed_at<=time.time(),'Future scrape timestamp refused'
        if observed_at<=after:return False
        assert row['health']=='up' and row['lastError']=='','Fresh successful scrape recovery required'
        observed=scrape(f,row,1)
        if not observed:return False
        evidence['recovery']=dict(target=row,query=observed);return True
    f.wait(recovered,'fresh exact scrape recovery',70)
    evidence['source_recovered']=source(f,startup,0)
    evidence['status']='PASS'
