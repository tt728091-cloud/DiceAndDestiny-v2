"""every 25 s until 07:21:20 or until all is drawn: cut out new minions, render finished packs"""
import subprocess,time,datetime,os,glob
P='venv/bin/python'; end=datetime.datetime.now().replace(hour=7,minute=21,second=20)
while True:
    a=subprocess.run([P,'tools/mineprep.py'],capture_output=True,text=True).stdout; b=subprocess.run([P,'tools/packs.py'],capture_output=True,text=True).stdout.strip()
    if b: print(time.strftime('%T'),b.replace('\n',' | '),flush=True)
    if datetime.datetime.now()>end or not os.path.exists('q/08-klein-qa-mz3-mine-3.json'): break
    time.sleep(25)
print('packs',len(glob.glob('bl/pk_*_top.png')),flush=True)
