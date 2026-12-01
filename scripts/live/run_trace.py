#!/usr/bin/env python3
"""Run one real Kubernetes controller arm with open-loop HTTP trace replay."""
import argparse,asyncio,csv,hashlib,json,os,re,signal,subprocess,threading,time,urllib.request,urllib.error
import aiohttp
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
K=[str(ROOT/'.tools/kubectl'),'--kubeconfig',str(ROOT/'live-kubeconfig'),'--request-timeout=15s']
NS='trace-benchmark'
# Reference HPA naming kept for continuity; paper text uses "soft/reference HPA".
POLICIES={
    'strawman_hpa':'hpa-baseline.yaml',
    'calibrated_hpa':'hpa-calibrated.yaml',
    'holtwinters':'phpa-holtwinters.yaml',
    'hpa_target70_only':'hpa-target70-only.yaml',
    'hpa_scaledown300_only':'hpa-scaledown300-only.yaml',
    'hpa_bounded_scaleup_only':'hpa-bounded-scaleup-only.yaml',
    'holtwinters_70':'phpa-holtwinters-70.yaml',
    'holtwinters_period8':'phpa-holtwinters-period8.yaml',
    'holtwinters_tuned':'phpa-holtwinters-tuned.yaml',
    'static_equal':'static-equal-capacity.yaml',
    'hpa_target60':'hpa-target60.yaml',
    'hpa_target80':'hpa-target80.yaml',
    'hpa_tuned_min7':'hpa-tuned-min7.yaml',
    'hpa_tuned_min5':'hpa-tuned-min5.yaml',
}
PREDICTIVE_ARMS={
    'holtwinters','holtwinters_70','holtwinters_period8','holtwinters_tuned'
}
STATIC_ARMS={'static_equal'}

def diagnostic_text(value, limit=2048):
    text=str(value or '')
    text=re.sub(r'(?i)(authorization:\s*bearer\s+|token[=:]\s*)\S+',r'\1[REDACTED]',text)
    return text[:limit]

def command_result(args, timeout=180):
    """Run kubectl and retain enough metadata to diagnose collection failures."""
    started=time.monotonic()
    try:
        p=subprocess.run(K+args,capture_output=True,text=True,timeout=timeout)
        return {'ok':p.returncode==0,'returncode':p.returncode,
                'stdout':p.stdout,'stderr':diagnostic_text(p.stderr),
                'duration_seconds':time.monotonic()-started,'timed_out':False}
    except subprocess.TimeoutExpired as exc:
        return {'ok':False,'returncode':None,'stdout':exc.stdout or '',
                'stderr':diagnostic_text(exc.stderr),'duration_seconds':time.monotonic()-started,
                'timed_out':True,'error':'TimeoutExpired'}

def command(args,check=True):
    result=command_result(args)
    if check and not result['ok']:
        raise RuntimeError(f"{args}: {result['stderr'] or result.get('error','command failed')}")
    return result['stdout'] if result['ok'] else json.dumps({'error':result['stderr'] or result.get('error','command failed')})

def collect_resource(args):
    """Return parsed API data plus explicit transport/parse/availability evidence."""
    result=command_result(args)
    diagnostic={k:result.get(k) for k in
                ('ok','returncode','stderr','duration_seconds','timed_out','error') if k in result}
    if not result['ok']:
        diagnostic['classification']='command_failure'
        return {'error':result['stderr'] or result.get('error','command failed')},diagnostic
    try:
        payload=json.loads(result['stdout'])
    except (TypeError,json.JSONDecodeError) as exc:
        diagnostic.update(classification='invalid_json',parse_error=str(exc),
                          stdout_bytes=len(result['stdout'].encode()))
        return {'error':f'invalid JSON response: {exc}'},diagnostic
    items=payload.get('items') if isinstance(payload,dict) else None
    diagnostic.update(classification='empty_response' if items==[] else 'success',
                      response_kind=payload.get('kind') if isinstance(payload,dict) else None,
                      item_count=len(items) if isinstance(items,list) else None,
                      stdout_bytes=len(result['stdout'].encode()))
    return payload,diagnostic
def cpu_m(value):
    if value.endswith('n'):return float(value[:-1])/1e6
    if value.endswith('u'):return float(value[:-1])/1e3
    if value.endswith('m'):return float(value[:-1])
    return float(value)*1000

def host_headroom():
    """Best-effort host resource headroom for ecological-validity checks."""
    info={'loadavg':list(os.getloadavg())}
    try:
        mem=Path('/proc/meminfo').read_text()
        for key in ('MemTotal','MemAvailable','MemFree','Buffers','Cached','SwapTotal','SwapFree'):
            match=re.search(rf'^{key}:\s+(\d+)\s+kB',mem,re.M)
            if match:info[key.lower()+'_kb']=int(match.group(1))
    except OSError:pass
    try:
        with open('/proc/stat') as f:parts=f.readline().split()
        # user nice system idle iowait irq softirq steal
        vals=[int(x) for x in parts[1:9]]
        idle=vals[3]+(vals[4] if len(vals)>4 else 0);total=sum(vals)
        info['cpu_stat']={'idle':idle,'total':total}
    except OSError:pass
    for psi_name in ('cpu','memory','io'):
        path=Path(f'/proc/pressure/{psi_name}')
        if path.exists():
            try:info[f'psi_{psi_name}']=path.read_text().strip()
            except OSError:pass
    return info

def reset(arm,out,static_replicas=None):
    command(['-n',NS,'delete','hpa,phpa','--all','--ignore-not-found=true'])
    command(['-n',NS,'delete','deployment','php-apache','--ignore-not-found=true','--wait=true'])
    command(['-n',NS,'wait','--for=delete','pod','-l','run=php-apache','--timeout=90s'],check=False)
    command(['-n',NS,'apply','-f',str(ROOT/'manifests/sample-app.yaml')])
    command(['-n',NS,'patch','svc','php-apache','-p','{"spec":{"type":"NodePort","ports":[{"port":80,"targetPort":80,"nodePort":30080}]}}'])
    if arm in STATIC_ARMS:
        replicas=int(static_replicas or 0)
        if replicas<1:
            raise RuntimeError('static_equal arm requires --static-replicas >= 1')
        command(['-n',NS,'scale','deploy/php-apache',f'--replicas={replicas}'])
        command(['-n',NS,'rollout','status','deploy/php-apache','--timeout=180s'])
        # Marker ConfigMap only; no HPA/PHPA controller is applied.
        command(['-n',NS,'apply','-f',str(ROOT/'policies'/POLICIES[arm])])
    else:
        command(['-n',NS,'rollout','status','deploy/php-apache','--timeout=120s'])
        # Unique CR UID and fresh process prevent predictor state crossing trials.
        if arm in PREDICTIVE_ARMS:
            command(['-n','phpa-system','rollout','restart','deploy/predictive-horizontal-pod-autoscaler'])
            command(['-n','phpa-system','rollout','status','deploy/predictive-horizontal-pod-autoscaler','--timeout=120s'])
        command(['-n',NS,'apply','-f',str(ROOT/'policies'/POLICIES[arm])])
    (out/'initial_objects.json').write_text(command(['-n',NS,'get','deploy,pods,hpa,phpa,configmap','-o','json']))
    for _ in range(30):
        try:
            with urllib.request.urlopen('http://127.0.0.1:18080/index.php',timeout=5) as r:
                if r.status==200:return
        except Exception:time.sleep(1)
    raise RuntimeError('Workload endpoint never became ready')

def run(args):
    out=ROOT/'results/live_trace_phase'/args.category/args.dataset/f'repeat{args.repeat}'/args.arm
    out.mkdir(parents=True,exist_ok=False)
    trace=ROOT/'data/live_traces'/f'{args.dataset}.csv'
    with trace.open() as f:rows=list(csv.DictReader(f))
    (out/'trace.csv').write_bytes(trace.read_bytes())
    def portable_arg(value):
        if isinstance(value,Path):
            return str(value.relative_to(ROOT)) if value.is_relative_to(ROOT) else str(value)
        return value
    metadata={key:portable_arg(value) for key,value in vars(args).items()}|{'started_utc':datetime.now(timezone.utc).isoformat(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'trace_sha256':hashlib.sha256(trace.read_bytes()).hexdigest(),
                        'policy_sha256':hashlib.sha256((ROOT/'policies'/POLICIES[args.arm]).read_bytes()).hexdigest(),
                        'workload_sha256':hashlib.sha256((ROOT/'manifests/sample-app.yaml').read_bytes()).hexdigest()}
    (out/'metadata.json').write_text(json.dumps(metadata,indent=2))
    shutdown=threading.Event();inflight={'count':0};state_path=args.runtime_state;state_stop=threading.Event()
    runtime={'active':False,'phase':'reset'}
    def write_state(active=None):
        if not state_path:return
        if active is not None:runtime['active']=active
        state_path.parent.mkdir(parents=True,exist_ok=True)
        cg=Path('/proc/self/cgroup').read_text().strip().split(':')[-1]
        value={'active':runtime['active'],'phase':runtime['phase'],'pid':os.getpid(),'pgid':os.getpgrp(),'cgroup':cg,
               'in_flight':inflight['count'],'run_directory':str(out.relative_to(ROOT)),
               'updated_utc':datetime.now(timezone.utc).isoformat()}
        temporary=state_path.with_suffix('.tmp');temporary.write_text(json.dumps(value)+'\n');temporary.replace(state_path)
    def request_stop(signum,frame):shutdown.set();write_state()
    signal.signal(signal.SIGTERM,request_stop);signal.signal(signal.SIGINT,request_stop);write_state()
    def publish_state():
        while not state_stop.wait(.25):write_state()
    state_thread=threading.Thread(target=publish_state,daemon=True);state_thread.start()
    try:reset(args.arm,out,static_replicas=args.static_replicas)
    except Exception as e:
        state_stop.set();state_thread.join();write_state(False)
        (out/'FAILED.txt').write_text(str(e));raise
    runtime.update(active=True,phase='replay');write_state()
    started=time.monotonic();stop=threading.Event();errors=[]
    def collect():
        with (out/'metrics.jsonl').open('w') as f:
            tick=0
            while True:
                record={'elapsed_seconds':time.monotonic()-started,'utc':datetime.now(timezone.utc).isoformat(),
                        'host_loadavg':os.getloadavg(),'host_headroom':host_headroom()}
                record['collection_diagnostics']={}
                for key,cmd in [('objects',['-n',NS,'get','deploy,pods,hpa,phpa','-o','json']),('pod_metrics',['get','--raw',f'/apis/metrics.k8s.io/v1beta1/namespaces/{NS}/pods'])]:
                    record[key],record['collection_diagnostics'][key]=collect_resource(cmd)
                record['collection_seconds']=time.monotonic()-started-record['elapsed_seconds']
                f.write(json.dumps(record)+'\n');f.flush();tick+=1
                if stop.is_set():break
                stop.wait(max(0,started+tick*5-time.monotonic()))
    collector=threading.Thread(target=collect);collector.start()
    schedule=[]
    for second in range(args.warmup):
        schedule.extend((second+j/4,'warmup') for j in range(4))
    for i,row in enumerate(rows):
        start=i*10
        if start>=args.duration:break
        width=min(10,args.duration-start);rate=float(row['target_rps']);count=round(rate*width)
        if count:schedule.extend((args.warmup+start+(j+.5)*width/count,'measurement') for j in range(count))
    async def replay():
        with (out/'requests.csv').open('w') as f:
            writer=csv.writer(f);writer.writerow(['planned_s','dispatch_s','complete_s','latency_s','status','error','phase'])
            tasks=set()
            connector=aiohttp.TCPConnector(limit=0,force_close=True)
            async with aiohttp.ClientSession(connector=connector,timeout=aiohttp.ClientTimeout(total=5,ceil_threshold=10)) as client:
                async def request(planned,phase):
                    inflight['count']+=1
                    dispatch=time.monotonic()-started;status=0;error=''
                    try:
                        async with client.get('http://127.0.0.1:18080/index.php') as r:
                            body=await r.read();status=r.status
                            if body.strip()!=b'OK!':error='unexpected_body'
                    except Exception as e:error=type(e).__name__+': '+str(e)
                    complete=time.monotonic()-started
                    writer.writerow([planned,dispatch,complete,complete-dispatch,status,error,phase])
                    inflight['count']-=1
                for planned,phase in schedule:
                    if shutdown.is_set():break
                    await asyncio.sleep(max(0,started+planned-time.monotonic()))
                    if shutdown.is_set():break
                    if len(tasks)<args.max_inflight:
                        task=asyncio.create_task(request(planned,phase));tasks.add(task);task.add_done_callback(tasks.discard)
                    else:writer.writerow([planned,time.monotonic()-started,time.monotonic()-started,0,0,'generator_capacity_drop',phase])
                if not shutdown.is_set():await asyncio.sleep(max(0,started+args.warmup+args.duration-time.monotonic()))
                if tasks:await asyncio.gather(*tasks)
    try:asyncio.run(replay())
    finally:
        stop.set();collector.join()
    (out/'final_objects.json').write_text(command(['-n',NS,'get','deploy,pods,hpa,phpa','-o','json']))
    (out/'events.json').write_text(command(['-n',NS,'get','events','-o','json']))
    log_window=f"{args.warmup+args.duration+300}s"
    (out/'operator.log').write_text(command(['-n','phpa-system','logs','deploy/predictive-horizontal-pod-autoscaler',f'--since={log_window}'],check=False))
    metadata.update(finished_utc=datetime.now(timezone.utc).isoformat(),scheduled_requests=len(schedule),elapsed_seconds=time.monotonic()-started)
    (out/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    runtime['phase']='finished';state_stop.set();state_thread.join();write_state(False)
    if shutdown.is_set():
        (out/'INTERRUPTED.json').write_text(json.dumps({'decision':'SAFETY_ABORTED','utc':datetime.now(timezone.utc).isoformat()},indent=2)+'\n')
        raise SystemExit(75)
    (out/'COMPLETE').write_text('collection completed; scientific validity requires verification\n')
    print(str(out),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',required=True);p.add_argument('--arm',choices=sorted(POLICIES),required=True)
    p.add_argument('--repeat',type=int,default=1);p.add_argument('--warmup',type=int,default=120);p.add_argument('--duration',type=int,default=420)
    p.add_argument('--category',default='runs')
    p.add_argument('--max-inflight',type=int,default=2048);p.add_argument('--runtime-state',type=Path)
    p.add_argument('--static-replicas',type=int,default=0,
                   help='Fixed replica count for static_equal arm (matched capacity control).')
    args=p.parse_args()
    # Stepped traces may need a longer predeclared window so a full low plateau
    # outlasts the unchanged 300 s tuned-HPA scale-down stabilization window.
    assert 0<args.duration<=1800
    if args.arm in STATIC_ARMS and args.static_replicas<1:
        raise SystemExit('static_equal requires --static-replicas >= 1')
    run(args)
