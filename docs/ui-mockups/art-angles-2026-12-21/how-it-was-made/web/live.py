"""Real-time browser test through the DevTools protocol: live.py scene "js" out.png  (js may push to LOG)"""
import subprocess,sys,json,time,base64,urllib.request,os,socket,struct,re
R=os.getcwd(); k,act,out=sys.argv[1:4]; port=9300+os.getpid()%600
h=open('web/board-page.html').read(); h=h.replace("window.__ready=1)","window.__ready=1).then(async()=>{try{"+(f"await scene('{k}');" if k!='harbour' else '')+"touched=true;yaw=ty=-.18;pit=tp=.5;dist=td;const LOG=window.LOG=[];const st=()=>LOG.push([hero.userData.o.hp,foe&&foe.userData.o.hp,!!hero.userData.out,!!(foe&&foe.userData.out),$('#roll').textContent,busy].join('/'));if(foe){await looks(hero);await looks(foe)};"+act+";st()}catch(e){window.ERR=String(e.stack||e)}window.__end=1})")
t=f'web/_l{port}.html'; open(t,'w').write(h)
p=subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new',f'--user-data-dir={R}/web/prof{port}','--enable-gpu','--use-angle=metal','--window-size=1200,750',f'--remote-debugging-port={port}','--remote-allow-origins=*',f'file://{R}/{t}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        try: ws=[x for x in json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json')) if x['type']=='page'][0]['webSocketDebuggerUrl']; break
        except Exception: time.sleep(.2)
    s=socket.create_connection(('127.0.0.1',port)); s.sendall(f"GET {ws.split(str(port))[1]} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n\r\n".encode()); b=b''
    while b'\r\n\r\n' not in b: b+=s.recv(1)
    rd=lambda n: (lambda buf: buf)(b''.join(iter(lambda st=[n]: (lambda c: (st.__setitem__(0,st[0]-len(c)),c)[1])(s.recv(min(st[0],1<<16))) if st[0]>0 else b'',b'')))
    def call(i,m,**a):
        d=json.dumps(dict(id=i,method=m,params=a)).encode(); L=len(d); s.sendall(bytes([0x81])+(bytes([0x80|L]) if L<126 else bytes([0x80|126])+struct.pack('>H',L) if L<65536 else bytes([0x80|127])+struct.pack('>Q',L))+b'\0\0\0\0'+d)
        while True:
            msg=b''
            while True:
                a0,a1=rd(2); n=a1&127; n=struct.unpack('>H',rd(2))[0] if n==126 else struct.unpack('>Q',rd(8))[0] if n==127 else n; msg+=rd(n)
                if a0&0x80: break
            j=json.loads(msg)
            if j.get('id')==i: return j.get('result',j)
    ev=lambda i,e: call(i,'Runtime.evaluate',expression=e,returnByValue=True)['result'].get('value')
    t0=time.time(); i=1
    while time.time()-t0<float(sys.argv[4] if len(sys.argv)>4 else 45):
        i+=1
        if ev(i,'window.__end||0'): break
        time.sleep(.3)
    print(k,round(time.time()-t0,1),'s end=',ev(900,'window.__end||0'),ev(901,'JSON.stringify([window.LOG,window.ERR])'))
    open(out,'wb').write(base64.b64decode(call(902,'Page.captureScreenshot',format='png')['data']))
finally: p.kill(); os.remove(t)
