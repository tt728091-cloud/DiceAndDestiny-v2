"""How long a tiny graphics job waits its turn (what a screen redraw feels). ~12 s."""
import time,statistics as st, mlx.core as mx
a=mx.random.normal((256,256)); mx.eval(a); t=[]; end=time.time()+12
while time.time()<end:
    s=time.perf_counter(); mx.eval(a@a); t.append((time.perf_counter()-s)*1000); time.sleep(.016)
t.sort(); print(f"n={len(t)} median={st.median(t):.1f}ms p95={t[int(len(t)*.95)]:.1f}ms worst={t[-1]:.1f}ms over33ms={sum(x>33 for x in t)/len(t):.0%}")
