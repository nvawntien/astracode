"""Offline old-status failure and authorization-first acceptance; no native proof."""
import copy,subprocess,unittest
from native_retirement import classify,verify_closure
from native_deadline import until_status,request_with_deadline

class Retirement(unittest.TestCase):
 def scenario(self,kind='revoked',verifier=verify_closure):
  now=[10.];rows=[];domain=dict(source='CLOCK_MONOTONIC',boot_id='same',time_namespace='same')
  transition=dict(clock=domain,started_monotonic=10.,committed_monotonic=10.01,
    before=dict(operation='op',monitoring='ready',operator_present=True),after=dict(operation='op',monitoring='retired',operator_present=False))
  if kind in ['no-grant','cached-positive']:transition['before']['operator_present']=False
  if kind=='missing-grant':del transition['before']['operator_present']
  if kind=='ambiguous-grant':transition['before']['operator_present']=1
  if kind=='missing':del transition['after']['monitoring']
  if kind=='inconsistent':transition['after']['operation']='wrong'
  if kind=='wallclock':transition['committed_monotonic']=1796539066.
  if kind=='clock-domain':transition['clock']=dict(domain,boot_id='different')
  def retire():now[0]=10.02;return transition
  def probe(deadline):
   initial=not rows
   now[0]+=.01
   status='200' if initial or now[0]<11.9 else '403'
   if not initial:
    if kind in ('404','502','late200'):status={'404':'404','502':'502','late200':'200'}[kind]
    if kind=='expired':status='403'
   rows.append(dict(accepted=status=='200',monotonic=now[0]))
   if kind=='late' and not initial:now[0]=deadline+.1
   return dict(exit=28 if kind=='transport' and not initial else 0,status=status)
  # Positive request completes before the actual transition interval.
  transition['started_monotonic']=10.01;transition['committed_monotonic']=10.015 if kind!='wallclock' else 1796539066.
  return verifier(probe,retire,lambda:kind!='unavailable',lambda:[] if kind=='no-audit' else rows,clock=lambda:now[0],sleep=lambda n:now.__setitem__(0,now[0]+n),clock_id=domain)
 def test_old_accepts_cached_positive_without_current_grant_new_refuses(self):
  import inspect,native_retirement
  code=inspect.getsource(verify_closure)
  line="    assert transition['before']['operator_present'] is True, 'Current authoritative operator grant required'\n"
  self.assertIn(line,code);namespace=dict(vars(native_retirement));exec(code.replace(line,''),namespace)
  for kind in ['no-grant','missing-grant','cached-positive','ambiguous-grant']:
   with self.subTest(kind=kind):
    self.assertEqual(self.scenario(kind,verifier=namespace['verify_closure'])['status'],'PASS')
    with self.assertRaises((AssertionError,KeyError)):self.scenario(kind)
 def test_active_positive_revoked_and_expired_route_available(self):
  for kind in ('revoked','expired'):
   result=self.scenario(kind);self.assertEqual(result['status'],'PASS');self.assertLessEqual(result['first_denial_monotonic'],result['security_deadline'])
 def test_errors_never_satisfy_authorization_and_no_late_success(self):
  for kind in ('404','502','late200','transport','late','unavailable','missing','inconsistent','wallclock','clock-domain','no-audit','no-grant','missing-grant','cached-positive','ambiguous-grant'):
   with self.subTest(kind=kind),self.assertRaises((AssertionError,KeyError)):self.scenario(kind)
 def test_old_integrated_exact403_assertion_fails_same_backend_shutdown_trace(self):
  now=[0.]
  def probe(deadline):
   now[0]+=.05;return dict(exit=0,status='200' if now[0]<.12 else '502' if now[0]<1.75 else '404')
  with self.assertRaises(AssertionError):until_status(probe,403,timeout=3,clock=lambda:now[0],sleep=lambda n:now.__setitem__(0,now[0]+n))
  self.assertEqual(self.scenario()['status'],'PASS')
 def test_404_requires_independent_route_state_and_never_denial(self):
  state=dict(monitoring='retired',operator_present=False,operation='op')
  route=dict(source='traefik-dynamic-readback',router_present=False,operation='op')
  self.assertEqual(classify('404',lifecycle=state,routing=route),'verified-route-retirement')
  for bad in ({},dict(route,operation='wrong'),dict(route,router_present=True),dict(route,source='inferred-from-status')):
   self.assertEqual(classify('404',lifecycle=state,routing=bad),'unverified-response')
  self.assertEqual(classify('502',lifecycle=state,routing=route),'backend-unavailable')
 def test_timeout_keeps_original_transport_provenance(self):
  rows=[];clock=iter([1.,1.51])
  def run(*a,**kw):raise subprocess.TimeoutExpired(a[0],kw['timeout'])
  value=request_with_deadline(['curl'],rows,run,deadline=1.5,clock=lambda:next(clock),utc=lambda:123.)
  self.assertEqual(value['exit'],124);self.assertEqual(rows[0]['started_utc'],123.);self.assertFalse(rows[0]['timely'])

class PhysicalShutdown(unittest.TestCase):
 def test_backend_loss_is_only_diagnostic_and_requires_independent_retirement(self):
  import json,tempfile
  from pathlib import Path
  from unittest.mock import patch
  from native_retirement import observe_shutdown
  for defect in [None,'200','transport','process','state','endpoint','unknown-endpoint']:
   with self.subTest(defect=defect),tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);public=root/'public.json';public.write_text(json.dumps(dict(cert_directory=tmp,host='fixture.invalid',node_ip='private')))
    class Fixture:
     def control(self,mode):return dict(monitoring='ready' if defect=='state' else 'retired')
     def kube(self,*args):return dict(items=[dict(endpoints=[dict(conditions=dict(ready=True) if defect=='endpoint' else {})])] if defect in ['endpoint','unknown-endpoint'] else [])
    class Child:
     def poll(self):return 1 if defect=='process' else 0
     def wait(self,timeout):return self.poll()
    def run(command,**kwargs):return subprocess.CompletedProcess(command,28 if defect=='transport' else 0,'200' if defect=='200' else '404','')
    if defect:
     with self.assertRaises(AssertionError):observe_shutdown(Fixture(),public,Child(),root/'requests.json',run)
    else:
     result=observe_shutdown(Fixture(),public,Child(),root/'requests.json',run)
     self.assertEqual(result['status'],'PASS');self.assertIn('not authorization',result['scope'])
     self.assertNotIn('authorization_decisions',result)
