# timm DINOv3 -> the names trellis2mlx expects (all qkv biases are zero in the original)
import os,numpy as np
from safetensors import safe_open
from safetensors.numpy import save_file
S=os.getcwd(); H=S+'/t3d/home/.cache/huggingface/hub'
t={}
with safe_open('models/dinov3/model.safetensors','numpy') as f:
    for k in f.keys(): t[k]=f.get_tensor(k)
o={'embeddings.cls_token':t['cls_token'],'embeddings.register_tokens':t['reg_token'],
   'embeddings.patch_embeddings.weight':t['patch_embed.proj.weight'],'embeddings.patch_embeddings.bias':t['patch_embed.proj.bias'],
   'norm.weight':t['norm.weight'],'norm.bias':t['norm.bias']}
z=np.zeros(1024,np.float32)
for i in range(24):
    b=f'blocks.{i}.'; l=f'layer.{i}.'
    q,k,v=np.split(t[b+'attn.qkv.weight'],3,0)
    for n,w in zip('qkv',(q,k,v)): o[l+f'attention.{n}_proj.weight']=np.ascontiguousarray(w)
    o[l+'attention.q_proj.bias']=z.copy(); o[l+'attention.v_proj.bias']=z.copy()
    o[l+'attention.o_proj.weight']=t[b+'attn.proj.weight']; o[l+'attention.o_proj.bias']=t[b+'attn.proj.bias']
    for n in ('norm1','norm2'):
        for p in ('weight','bias'): o[l+f'{n}.{p}']=t[b+f'{n}.{p}']
    o[l+'layer_scale1.lambda1']=t[b+'gamma_1']; o[l+'layer_scale2.lambda1']=t[b+'gamma_2']
    for a,c in (('up_proj','fc1'),('down_proj','fc2')):
        for p in ('weight','bias'): o[l+f'mlp.{a}.{p}']=t[b+f'mlp.{c}.{p}']
d=H+'/models--facebook--dinov3-vitl16-pretrain-lvd1689m/snapshots/local'; os.makedirs(d,exist_ok=True)
save_file(o,d+'/model.safetensors'); print(len(o))
def ln(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    if not os.path.lexists(dst): os.symlink(src,dst)
ln(S+'/models/trellis2',H+'/models--microsoft--TRELLIS.2-4B/snapshots/af44b45f2e35a493886929c6d786e563ec68364d')
ln(S+'/models/trellis1',H+'/models--microsoft--TRELLIS-image-large/snapshots/25e0d31ffbebe4b5a97464dd851910efc3002d96')
