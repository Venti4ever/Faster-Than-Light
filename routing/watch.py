"""Example AI line monitor for the current Windows user. No third-party packages."""
import os, pathlib, re, time, sys, json, ctypes, threading, urllib.parse, concurrent.futures
P=pathlib.Path
root=P(os.environ["LOCALAPPDATA"])/"FTL-Example-Monitor"
root.mkdir(exist_ok=True)
cfg=P(os.environ["APPDATA"])/"io.github.clash-verge-rev.clash-verge-rev"/"clash-verge.yaml"
url="https://www.google.com/generate_204"
group="🎬ai"
# Same route labels as override.js. First two are the preferred pair.
allowed = ["JP-01", "JP-02", "SG-01", "US-13"]
def canonical(name):
    return re.sub(r"\|v[0-9]+$", "", name)
def log(s):
    f=root/"status.log"
    with f.open("w" if f.exists() and f.stat().st_size>128000 else "a",encoding="utf8") as t:
        print(time.strftime("%F %T"),s,file=t)
def api(path):
    s=cfg.read_text(encoding="utf8")
    pipe=re.search(r"^external-controller-pipe: (.*)",s,re.M)[1].strip("' \"").replace("sidecar-release","production")
    if not re.fullmatch(r"\\\\\.\\pipe\\verge-mihomo-production-[a-zA-Z0-9-]+",pipe): raise ValueError()
    key=re.search(r"^secret: (.*)",s,re.M)[1].strip("' \"")
    with open(pipe,'r+b',buffering=0) as a:
        a.write(('GET '+path+' HTTP/1.0\r\nHost: localhost\r\nAuthorization: Bearer '+key+'\r\nConnection: close\r\n\r\n').encode())
        b=bytearray()
        while True:
            try: c=a.read(65536)
            except BrokenPipeError:break
            if not c:break
            b.extend(c)
    return json.loads(b.split(b'\r\n\r\n',1)[1])
def probe(node):
    path='/proxies/'+urllib.parse.quote(node,safe='')+'/delay?timeout=5000&url='+urllib.parse.quote(url,safe='')+'&expected=204'
    return api(path).get('delay',0)
def classify(nodes,ok):
    if not ok:return 'down','AI 线路全部未通过连通性检查。请检查网络或订阅。请核对线路健康状态。'
    if len(ok)==1:return 'last','AI 仅剩一条可用线路。\n'+ok[0]+'\n请检查网络或订阅。'
    if all(canonical(n) not in allowed[:2] for n in ok):return 'backup','首选线路未通过检查，请核对备用线路。'
    return 'ok',''
def inspect():
    a=api('/proxies')['proxies']
    g=a.get(group,{})
    ns=g.get('all',[])
    if g.get('type')!='Fallback' or not ns or any(canonical(n) not in allowed for n in ns):
        return 'config','当前订阅未启用预期的 AI 分流。请检查 Clash 策略组。'
    current=g['now']
    if current==ns[0] and all(a[n]['alive'] for n in ns) and len(ns)>1 and canonical(current) in allowed[:2]:
        delay=probe(current)
        if delay:
            log(f'{current} {delay} ms')
            return 'ok',''
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        delays=list(pool.map(probe,ns))
    ok=[n for n,v in zip(ns,delays) if v]
    log(str(delays)+' '+api('/proxies')['proxies'][group]['now'])
    return classify(ns,ok)
def popup(msg):
    ctypes.windll.user32.MessageBoxTimeoutW(None,msg,'Clash · AI 线路提醒',0x40030,0,45000)
def run():
    k=ctypes.windll.kernel32
    k.CreateMutexW.restype=ctypes.c_void_p
    mutex=k.CreateMutexW(None,False,'Local\\FTLExample_v1')
    if not mutex or k.GetLastError()==183:return
    stop=root/'stop'
    stop.unlink(missing_ok=True)
    log('started')
    grace=time.monotonic()+120
    previous='ok'
    repeat=0
    notified='ok'
    while not stop.exists():
        try: state,msg=inspect()
        except Exception as e:
            log(type(e).__name__)
            state,msg='unknown','无法读取 Clash 内核状态，请检查 Clash 是否正在运行。'
        repeat=repeat+1 if previous==state else 1
        previous=state
        if repeat>=2 and state!=notified and (state!='unknown' or time.monotonic()>grace):
            log(state)
            if msg:threading.Thread(target=popup,args=(msg,),daemon=True).start()
            notified=state
        for _ in range(12 if state!='ok' and repeat==1 else 60):
            if stop.exists():break
            time.sleep(1)
    log('stopped')
if __name__=='__main__':
    if '--self-test' in sys.argv:
        for count, expected in enumerate(['ok','ok','backup','last','down']):
            assert classify(allowed, allowed[count:])[0] == expected
        assert canonical('JP-01|v123') == 'JP-01'
        print('Five alert classifications passed offline.')
    elif '--check' in sys.argv:print(inspect())
    elif '--stop' in sys.argv:(root/'stop').touch()
    else:run()
