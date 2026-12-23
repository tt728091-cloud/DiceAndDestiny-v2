"""Resumable batch image runner. usage: gen.py <engine> <jobs.json> <outdir>
job: {id, prompt, w, h, seed, refs?:[paths], steps?}"""
import sys, json, time, os, gc
from pathlib import Path
S=Path(__file__).resolve().parent.parent
engine, jobs, out = sys.argv[1], json.load(open(sys.argv[2])), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
from mflux.models.common.config import ModelConfig
import mlx.core as mx
todo=[j for j in jobs if not (out/f"{j['id']}.png").exists()]
print(len(todo),'of',len(jobs),'to do',flush=True)
if not todo: sys.exit()
model=None
def load(edit):
    if engine=='klein':
        from mflux.models.flux2.variants import Flux2Klein, Flux2KleinEdit
        C=Flux2KleinEdit if edit else Flux2Klein
        return C(model_path=str(S/'models/klein'), model_config=ModelConfig.flux2_klein_4b())
    if engine=='zimage':
        from mflux.models.z_image import ZImageTurbo
        return ZImageTurbo(model_path=str(S/'models/zimage'), model_config=ModelConfig.z_image_turbo())
    if engine=='qwen':
        from mflux.models.qwen.variants.txt2img.qwen_image import QwenImage
        return QwenImage(model_path=str(S/'models/qwen'), model_config=ModelConfig.qwen_image(), lora_paths=[str(S/'models/lora/Qwen-Image-2512-Lightning-8steps-V1.0-bf16.safetensors')], lora_scales=[1.0])
steps={'klein':4,'zimage':9,'qwen':8}[engine]
todo.sort(key=lambda j: bool(j.get('refs')))
mode=None
for j in todo:
    e=bool(j.get('refs'))
    if model is None or e!=mode:
        model=None; gc.collect(); mx.clear_cache(); t=time.time(); model=load(e); mode=e; print('loaded',round(time.time()-t),'s',flush=True)
    t=time.time()
    kw=dict(seed=j.get('seed',1),prompt=j['prompt'],num_inference_steps=j.get('steps',steps),height=j['h'],width=j['w'])
    if e: kw['image_paths']=j['refs']
    if engine=='qwen': kw['guidance']=1.0
    try:
        im=model.generate_image(**kw)
        im=getattr(im,'image',im); im.save(out/f"{j['id']}.tmp.png"); os.rename(out/f"{j['id']}.tmp.png", out/f"{j['id']}.png")
        print(j['id'],round(time.time()-t),'s',flush=True)
    except Exception as ex: print('FAIL',j['id'],repr(ex)[:300],flush=True)
    if hasattr(model,'prompt_cache'): model.prompt_cache.clear()
    gc.collect(); mx.clear_cache()
