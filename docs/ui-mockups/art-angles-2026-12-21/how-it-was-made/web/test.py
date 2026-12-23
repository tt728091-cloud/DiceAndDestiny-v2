import subprocess,sys
h=open('web/board-page.html').read(); k=sys.argv[1]; act=sys.argv[2]; ms=sys.argv[3]; out=sys.argv[4]
h=h.replace("window.__ready=1)","window.__ready=1).then(async()=>{"+(f"await scene('{k}');" if k!='harbour' else '')+f"touched=true;yaw=ty={sys.argv[5] if len(sys.argv)>5 else -.18};pit=tp=.5;dist=td;{act}}})")
open('web/_t.html','w').write(h)
r=subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--user-data-dir='+__import__('os').getcwd()+'/web/prof','--enable-gpu','--use-angle=metal','--window-size=1200,750','--timeout='+ms,'--virtual-time-budget='+ms,'--enable-logging=stderr','--screenshot='+out,'file://'+__import__('os').getcwd()+'/web/_t.html'],capture_output=True,text=True,timeout=40); print([l[-160:] for l in r.stderr.splitlines() if 'CONSOLE' in l or 'rror' in l][:6])
