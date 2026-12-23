import bpy,numpy as np,sys
a=sys.argv[sys.argv.index('--')+1:]
im=bpy.data.images.load(a[0]); w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,4); l=(p[...,:3]*[.2126,.7152,.0722]).sum(-1,keepdims=True); print('mean',p[...,:3].mean((0,1)),'max',p.max()); l=np.minimum(l,6.); q=(np.minimum(p[...,:3],6.)*.22+l*.78)*np.array([.86,1.02,.96]); p[...,:3]=q; o=bpy.data.images.new('o',w,h,float_buffer=True); o.pixels.foreach_set(p.ravel().astype(np.float32)); o.file_format='HDR'; o.filepath_raw=a[1]; o.save(); print('saved',q.mean((0,1)))
