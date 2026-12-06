"""Actual synthetic source prerequisites, checked before production admission."""
import json,time
MODES=('auth-service','problem-service','submission-service','judge-worker','envoy')

def log_record(raw,mode):
    rows=[json.loads(line) for line in raw.splitlines() if line.startswith('{')]
    rows=[r for r in rows if r.get('service')==mode and r.get('message')=='Synthetic fixture verdict' and r.get('event')=='submission.verdict.persisted']
    assert rows,'Actual expected synthetic record required'
    row=rows[-1]
    assert row['correlation_id'] and row['attempt_id'] and row['submission_id']>0
    assert 'M014_CENTRAL_SENSITIVE_SENTINEL' not in raw,'Sensitive field reached synthetic stdout'
    return row

def verify_sources(cluster,image,output):
    result=dict(status='PASS',nodes=cluster.nodes,image=image,modes={})
    for mode in MODES:
        role='judge' if mode=='judge-worker' else 'app';namespace='astracode-judge' if role=='judge' else 'astracode-app'
        deadline=time.monotonic()+30
        def remaining():
            value=deadline-time.monotonic();assert value>0,'Source startup deadline';return value
        def observe():
            pod=json.loads(cluster.kubectl('-n',namespace,'get','pod/'+mode,'-o','json',timeout=remaining()))
            assert pod['spec']['containers'][0]['image']==image,'Unexpected source image'
            if pod.get('status',{}).get('phase')!='Running':return False
            assert pod['spec']['nodeName']==role,'Unexpected source placement'
            status=pod['status']['containerStatuses'][0]
            assert status['restartCount']==0,'Synthetic source restarted before admission'
            if not status['ready'] or 'running' not in status['state']:return False
            probe=json.loads(cluster.kubectl('-n',namespace,'exec',mode,'--','/fixture','workload-probe',mode,timeout=remaining()))
            assert probe['status']=='PASS' and probe['mode']==mode and probe['health_status']==probe['metrics_status']==200
            raw=cluster.kubectl('-n',namespace,'logs',mode,'--tail=10',timeout=remaining());record=log_record(raw,mode)
            containers=json.loads(cluster.exec(role,'/bin/crictl','ps','-o','json',timeout=remaining()))['containers']
            actual=next(c for c in containers if c['labels'].get('io.kubernetes.pod.uid')==pod['metadata']['uid'] and c['metadata']['name']==mode)
            assert actual['image']['userSpecifiedImage']==image,'CRI source image differs'
            assert time.monotonic()<=deadline,'Source startup deadline'
            result['modes'][mode]=dict(status='PASS',node=role,pod_uid=pod['metadata']['uid'],container_id=actual['id'],image=actual['image'],image_ref=actual.get('imageRef'),container=status,probe=probe,record=record)
            return True
        cluster.wait(observe,'source startup before admission: '+mode,30)
    output.write_text(json.dumps(result,indent=2)+'\n')
    return result


def source_health(cluster,modes=MODES,*,deadline=None,clock=None):
    """One Pod list plus localhost exec per source, within one fixed budget."""
    clock=time.monotonic if clock is None else clock
    end=min(clock()+10,deadline) if deadline is not None else clock()+10
    assert modes and len(set(modes))==len(modes) and set(modes)<=set(MODES),'Fixed sources required'
    def remaining():
        value=end-clock();assert value>0,'Source health deadline';return value
    pods=json.loads(cluster.kubectl('get','pods','-A','-o','json',timeout=remaining()))['items']
    result={}
    for mode in modes:
        namespace='astracode-judge' if mode=='judge-worker' else 'astracode-app'
        pod=next(p for p in pods if p['metadata']['name']==mode and p['metadata']['namespace']==namespace)
        probe=json.loads(cluster.kubectl('-n',namespace,'exec',mode,'--','/fixture','workload-probe',mode,timeout=remaining()))
        status=pod['status']['containerStatuses'][0]
        assert probe['status']=='PASS' and probe['mode']==mode and probe['health_status']==probe['metrics_status']==200
        assert status['ready'] and pod['status']['phase']=='Running'
        assert status['containerID'].startswith('containerd://'),'Actual container identity required'
        assert clock()<=end,'Source health deadline'
        result[mode]=dict(uid=pod['metadata']['uid'],image=pod['spec']['containers'][0]['image'],node=pod['spec']['nodeName'],
                          container_id=status['containerID'].removeprefix('containerd://'),
                          ready=True,restarts=status['restartCount'],health_status=probe['health_status'],metrics_status=probe['metrics_status'])
    return result


def source_continuity(sources,startup):
    """Bind every health snapshot to the pre-admission startup evidence."""
    assert startup['status']=='PASS' and set(startup['modes'])==set(MODES)
    assert set(sources)==set(MODES),'All original sources required'
    for mode,row in sources.items():
        original=startup['modes'][mode]
        assert original['status']=='PASS' and row['ready'] is True and row['health_status']==row['metrics_status']==200
        assert row['uid']==original['pod_uid'] and row['image']==original['image']['userSpecifiedImage']==startup['image'],'Source identity differs from startup'
        assert row['node']==original['node'] and row['container_id']==original['container_id'],'Source placement/container differs from startup'
        assert row['restarts']==original['container']['restartCount']==0,'Source restart since startup'
