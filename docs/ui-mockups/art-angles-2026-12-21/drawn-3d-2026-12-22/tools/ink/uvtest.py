from k import *; import xatlas,time; L=np.load(W+'regent_light.npz'); V,T,r=L['v'],L['t'],L['r'][L['t'][:,0]]
for reg in(0,6,8):
    t=T[r==reg]; u,i=np.unique(t,return_inverse=True); v=V[u]; t=i.reshape(-1,3); La=lap(len(v),t)
    for sm,cost,nd,rd in((0,2,2,.01),(0,8,1.2,.01),(3,8,1.2,.01),(6,16,.6,.01),(6,40,.3,.0),(12,40,.3,.0)):
        at=xatlas.Atlas(); at.add_mesh(smooth(v,La,sm).astype(np.float32),t.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=float(cost); co.normal_deviation_weight=nd; co.roundness_weight=rd; po=xatlas.PackOptions(); po.resolution=1024; po.padding=3; t0=time.time(); at.generate(co,po)
        vm,f,uv=at[0]; e,g=uv[f][:,1]-uv[f][:,0],uv[f][:,2]-uv[f][:,0]; a2=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])/2; print(reg,'smooth',sm,'cost',cost,'charts',at.chart_count,'real use %.2f'%a2.sum(),'%.1fs'%(time.time()-t0))
