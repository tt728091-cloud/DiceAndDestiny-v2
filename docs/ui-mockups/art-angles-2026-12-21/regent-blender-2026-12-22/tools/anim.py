"""Put the movement on the bones as Blender actions, then export the game file."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import time,os
T0=time.time(); bpy.ops.wm.open_mainfile(filepath=R+'/work/regent.blend'); arm=bpy.data.objects['RegentRig']; sc=bpy.context.scene; sc.render.fps=30
import rig; NM=rig.NAMES; bs=arm.data.bones; Mb=np.array([np.array(bs[n].matrix_local)[:3,:3] for n in NM]); H=np.array([np.array(bs[n].matrix_local)[:3,3] for n in NM]); par=np.array([rig.IX[rig.B[n]['p']] if rig.B[n]['p'] else -1 for n in NM]); LOC={'root','hips','bowl','orb','hand.L','hand.R'}
def quat(M):
    from scipy.spatial.transform import Rotation as Q
    q=Q.from_matrix(M.reshape(-1,3,3)).as_quat().reshape(M.shape[:2]+(4,))[...,[3,0,1,2]]; s=np.ones(q.shape[:2]); d=(q[1:]*q[:-1]).sum(-1); s[1:]=np.cumprod(np.where(d<0,-1,1),0); return q*s[...,None]
for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
ad=arm.animation_data_create()
for n in ('idle','walk','attack','hit','rise','death'):
    d=np.load(R+f'/work/mo_{n}.npz'); Rw,P,S=d['R'].astype(float),d['P'].astype(float),d['S']; F=len(Rw); Rp=np.where((par>=0)[None,:,None,None],Rw[:,par],np.eye(3)); Pp=np.where((par>=0)[None,:,None],P[:,par],0.); hp=np.where((par>=0)[:,None],H[par],0.)
    loc_=np.einsum('bji,fbjk,fbkl,blm->fbim',Mb,np.swapaxes(Rp,2,3),Rw,Mb); q=quat(loc_); l=np.einsum('bji,fbj->fbi',Mb,np.einsum('fbji,fbj->fbi',Rp,P-Pp)-(H-hp)[None]); off=np.abs(l).max(0).max(1); print(n,'left over shift',{NM[i]:round(float(off[i]),4) for i in np.argsort(-off)[:6] if NM[i] not in LOC})
    a=bpy.data.actions.new(n); a.use_fake_user=True; sl=a.slots.new(id_type='OBJECT',name='RegentRig'); st=a.layers.new('L').strips.new(type='KEYFRAME'); cb=st.channelbag(sl,ensure=True); fr=np.arange(F,dtype=np.float32)
    def curve(path,i,v): fc=cb.fcurves.new(path,index=i); fc.keyframe_points.add(F); c=np.empty(F*2,np.float32); c[0::2]=fr; c[1::2]=v; fc.keyframe_points.foreach_set('co',c); fc.keyframe_points.foreach_set('interpolation',np.full(F,1,np.int32)); fc.update()
    for b,nm in enumerate(NM):
        for i in range(4): curve(f'pose.bones["{nm}"].rotation_quaternion',i,q[:,b,i])
        if nm in LOC or off[b]>.002:
            for i in range(3): curve(f'pose.bones["{nm}"].location',i,l[:,b,i])
        if nm=='orb':
            for i in range(3): curve(f'pose.bones["{nm}"].scale',i,S[:,b])
ad.action=bpy.data.actions['idle']; ad.action_slot=ad.action.slots[0]; sc.frame_end=240; bpy.ops.wm.save_as_mainfile(filepath=R+'/work/regent_anim.blend'); print('blend %.0fs'%(time.time()-T0),flush=True)
bpy.ops.export_scene.gltf(filepath=R+'/work/regent.glb',export_format='GLB',export_image_format='NONE' if '--noimg' in sys.argv else 'JPEG',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_optimize_animation_size=False,export_tangents=True,export_def_bones=False,export_all_influences=False,export_skins=True,export_yup=True,export_apply=False)
print('GLB %.1f MB  %.0fs'%(os.path.getsize(R+'/work/regent.glb')/1e6,time.time()-T0))
