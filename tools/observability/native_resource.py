"""Minimum 30-minute, same-cluster resource acceptance with fixed thresholds."""
import json,math,time
from pathlib import Path
LIMITS={'alloy':(.2,256*1024**2),'victorialogs':(.3,384*1024**2),'prometheus':(.5,512*1024**2),'grafana':(1.,768*1024**2)}

def evaluate(samples,latencies,duration):
    if duration<1800 or len(samples)<2:raise AssertionError('At least 1800 measured seconds required')
    result=dict(duration_seconds=duration,components={})
    for name,(cpu_limit,memory_limit) in LIMITS.items():
        rows=[s['components'][name] for s in samples];elapsed=samples[-1]['monotonic']-samples[0]['monotonic']
        cpu=(rows[-1]['cpu']['usage_usec']-rows[0]['cpu']['usage_usec'])/1e6
        average=cpu/elapsed;peak=max(r['working_set'] for r in rows)
        assert peak<=.8*memory_limit,(name,'working-set threshold',peak,memory_limit)
        assert average<cpu_limit,(name,'CPU threshold',average)
        assert len({r['uid'] for r in rows})==1,(name,'Pod replaced')
        assert all(r['ready'] for r in rows),(name,'readiness lost')
        assert all(r['restarts']==rows[0]['restarts'] for r in rows),(name,'restart')
        assert all(r['memory_events'].get('oom_kill',0)==rows[0]['memory_events'].get('oom_kill',0) for r in rows),(name,'OOM')
        result['components'][name]=dict(cpu_core_seconds=cpu,average_cpu=average,peak_working_set=peak,peak_rss=max(r['rss'] for r in rows),peak_memory_current=max(r['memory_current'] for r in rows),cpu_limit=cpu_limit,memory_limit=memory_limit,throttled_seconds=(rows[-1]['cpu'].get('throttled_usec',0)-rows[0]['cpu'].get('throttled_usec',0))/1e6,restarts_during_window=0,oom_kills_during_window=0,log_bytes_peak=max(sum(f['bytes'] for f in r['logs']) for r in rows),largest_log_file=max((f['bytes'] for r in rows for f in r['logs']),default=0))
    assert max(s['active_series'] for s in samples)<=6000,'active series budget'
    assert max(s['head_series'] for s in samples)<=6000,'head series budget'
    assert all(s['storage']['image_bytes']==4294967296 for s in samples),'fixed filesystem'
    assert max(s['storage']['used'] for s in samples)<.8*4294967296,'filesystem high water'
    assert min(s['storage']['parent_free'] for s in samples)>=8589934592,'parent reserve'
    assert all(s['storage']['plugin_bytes']==237485520 for s in samples),'complete signed plugin footprint'
    assert latencies and all(v>=0 for v in latencies),'browser query observations required'
    ordered=sorted(latencies);p95=ordered[math.ceil(.95*len(ordered))-1]
    assert p95<=5000,('browser query p95 milliseconds',p95)
    elapsed=samples[-1]['monotonic']-samples[0]['monotonic']
    result.update(status='PASS',active_series_peak=max(s['active_series'] for s in samples),head_series_peak=max(s['head_series'] for s in samples),storage_high_water=max(s['storage']['used'] for s in samples),parent_free_min=min(s['storage']['parent_free'] for s in samples),plugin_bytes=samples[-1]['storage']['plugin_bytes'],wal_peak=max(s['storage']['wal'] for s in samples),head_chunks_peak=max(s['storage']['head_chunks'] for s in samples),compactions=samples[-1]['compactions']-samples[0]['compactions'],ingested_rows_per_second=(samples[-1]['rows_ingested']-samples[0]['rows_ingested'])/elapsed,samples_per_second=(samples[-1]['samples_appended']-samples[0]['samples_appended'])/elapsed,browser_queries=len(latencies),browser_p95_ms=p95,browser_max_ms=max(latencies),api_tail_connections_peak=max(s['components']['alloy']['api_connections'] for s in samples),k3s_aggregate_average_cpu=(samples[-1]['k3s_cpu_ticks']-samples[0]['k3s_cpu_ticks'])/samples[-1]['ticks_per_second']/elapsed,observation_scope='kubelet cgroup working set/RSS; cgroup CPU including guard/child; K3s aggregate control-plane CPU is not an isolated causal API-overhead estimate')
    return result

def measure(cluster,output,duration):
    if duration<1800:raise ValueError('Minimum thirty minutes required')
    start=time.monotonic();start_utc=time.time();samples=[];result={}
    (output/'resource-start.json').write_text(json.dumps(dict(utc=start_utc,monotonic=start)))
    print('RESOURCE_WINDOW_STARTED',flush=True)
    try:
        with (output/'resource-samples.jsonl').open('w') as stream:
            while True:
                if (output/'abort-validation').exists():raise RuntimeError('Acceptance owner requested stop; incomplete window')
                value=json.loads(cluster.exec('app','env','M014_NATIVE_STACK=1','python3','-B','/src/tools/observability/native-resource-node.py',timeout=30));samples.append(value);stream.write(json.dumps(value)+'\n');stream.flush()
                elapsed=time.monotonic()-start
                if len(samples)%6==0:print('RESOURCE_SECONDS',round(elapsed),flush=True)
                if elapsed>=duration:break
                time.sleep(min(10,duration-elapsed))
        (output/'resource-end.json').write_text(json.dumps(dict(utc=time.time(),monotonic=time.monotonic())))
        deadline=time.monotonic()+30
        while not (output/'resource-browser.json').exists():
            if time.monotonic()>=deadline:raise AssertionError('Resource browser result unavailable')
            time.sleep(.25)
        browser=json.loads((output/'resource-browser.json').read_text());assert browser['status']=='PASS',browser
        latencies=[v['elapsed_ms'] for v in browser['queries'] if v['started_utc']>=start_utc*1000]
        result=evaluate(samples,latencies,samples[-1]['monotonic']-start)
    except BaseException as error:result=dict(status='BLOCKED',error=type(error).__name__+': '+str(error));raise
    finally:(output/'resource-result.json').write_text(json.dumps(result,indent=2)+'\n')
