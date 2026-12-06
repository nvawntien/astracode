"""Structured network evidence; execution errors are never security denials."""
import json

def classify(process, expected):
    if process.returncode != 0:
        raise RuntimeError('Probe execution failed (exit '+str(process.returncode)+')')
    try:
        value=json.loads(process.stdout)
    except (ValueError,TypeError) as error:
        raise RuntimeError('Structured probe result unavailable') from error
    if (set(value)!={'kind','reason','status','elapsed_ms'} or type(value['elapsed_ms'])!=int
            or value['elapsed_ms']<0 or type(value['status'])!=int):
        raise ValueError('Invalid probe evidence')
    network=(value['kind']=='network_denial' and value['status']==0
             and value['reason'] in {'timeout','refused','reset','unreachable'})
    http=(value['kind']=='http' and value['reason']=='response' and 100<=value['status']<=599)
    if expected=='network' and network:return value
    if expected=='http' and http:return value
    if expected=='operator-denial' and (network or (http and value['status']==403)):return value
    raise AssertionError('Expected '+expected+', observed '+str(value))
