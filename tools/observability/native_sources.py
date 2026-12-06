"""Actual synthetic source prerequisites, checked before production admission."""
import json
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
        def observe():
            pod=json.loads(cluster.kubectl('-n',namespace,'get','pod/'+mode,'-o','json'))
            assert pod['spec']['containers'][0]['image']==image,'Unexpected source image'
            if pod.get('status',{}).get('phase')!='Running':return False
            assert pod['spec']['nodeName']==role,'Unexpected source placement'
            status=pod['status']['containerStatuses'][0]
            assert status['restartCount']==0,'Synthetic source restarted before admission'
            if not status['ready'] or 'running' not in status['state']:return False
            probe=json.loads(cluster.kubectl('-n',namespace,'exec',mode,'--','/fixture','workload-probe',mode))
            assert probe['status']=='PASS' and probe['mode']==mode and probe['health_status']==probe['metrics_status']==200
            raw=cluster.kubectl('-n',namespace,'logs',mode,'--tail=10');record=log_record(raw,mode)
            containers=json.loads(cluster.exec(role,'/bin/crictl','ps','-o','json'))['containers']
            actual=next(c for c in containers if c['labels'].get('io.kubernetes.pod.uid')==pod['metadata']['uid'] and c['metadata']['name']==mode)
            assert actual['image']['userSpecifiedImage']==image,'CRI source image differs'
            result['modes'][mode]=dict(status='PASS',node=role,pod_uid=pod['metadata']['uid'],container_id=actual['id'],image=actual['image'],image_ref=actual.get('imageRef'),container=status,probe=probe,record=record)
            return True
        cluster.wait(observe,'source startup before admission: '+mode,30)
    output.write_text(json.dumps(result,indent=2)+'\n')
    return result


def source_health(cluster):
    """Management exec probes localhost; never depend on disallowed Pod ingress."""
    result={}
    for mode in MODES:
        namespace='astracode-judge' if mode=='judge-worker' else 'astracode-app'
        pod=json.loads(cluster.kubectl('-n',namespace,'get','pod/'+mode,'-o','json'))
        probe=json.loads(cluster.kubectl('-n',namespace,'exec',mode,'--','/fixture','workload-probe',mode))
        status=pod['status']['containerStatuses'][0]
        assert probe['status']=='PASS' and probe['mode']==mode and probe['health_status']==probe['metrics_status']==200
        assert status['ready'] and pod['status']['phase']=='Running'
        result[mode]=dict(uid=pod['metadata']['uid'],image=pod['spec']['containers'][0]['image'],
                          ready=True,restarts=status['restartCount'],health_status=probe['health_status'],metrics_status=probe['metrics_status'])
    return result
