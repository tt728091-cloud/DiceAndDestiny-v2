"""cut out every new conversion in cand/mine -> fig/m-<name>.png"""
import glob,os,subprocess
N=[f'm-{os.path.basename(p)[:-4]}={p}' for p in sorted(glob.glob('cand/mine/*.png')) if '.tmp' not in p and not os.path.exists(f'fig/m-{os.path.basename(p)[:-4]}.png')]
print(len(N)); 
for i in range(0,len(N),12): subprocess.run(['venv/bin/python','tools/prep.py']+N[i:i+12])
