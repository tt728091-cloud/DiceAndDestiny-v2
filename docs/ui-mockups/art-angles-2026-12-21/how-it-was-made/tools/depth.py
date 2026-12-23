"""depth.py in.png out.png ...: 16-bit relative depth (bright = near) with Depth Anything V2 Small on this Mac."""
import sys,CoreML,Quartz,Vision,numpy as np
from Foundation import NSURL
from PIL import Image
S='/'.join(__file__.split('/')[:-2]) or '.'
u,e=CoreML.MLModel.compileModelAtURL_error_(NSURL.fileURLWithPath_(f'{S}/models/depth/da.mlpackage'),None); m,e=CoreML.MLModel.modelWithContentsOfURL_error_(u,None)
vm,e=Vision.VNCoreMLModel.modelForMLModel_error_(m,None); a=sys.argv[1:]
for i,o in zip(a[::2],a[1::2]):
    ci=Quartz.CIImage.imageWithContentsOfURL_(NSURL.fileURLWithPath_(i)); r=Vision.VNCoreMLRequest.alloc().initWithModel_(vm); r.setImageCropAndScaleOption_(2)
    h=Vision.VNImageRequestHandler.alloc().initWithCIImage_options_(ci,{}); ok,e=h.performRequests_error_([r],None); b=r.results()[0].pixelBuffer()
    w,hh=Quartz.CVPixelBufferGetWidth(b),Quartz.CVPixelBufferGetHeight(b); Quartz.CVPixelBufferLockBaseAddress(b,1); rb=Quartz.CVPixelBufferGetBytesPerRow(b); f=Quartz.CVPixelBufferGetPixelFormatType(b)
    raw=Quartz.CVPixelBufferGetBaseAddress(b); t=np.float16 if f==0x4C303068 else (np.float32 if f==0x66646570 or f==0x4C303066 else np.uint8)
    d=np.frombuffer(raw.as_buffer(rb*hh) if hasattr(raw,'as_buffer') else raw[:rb*hh],dtype=t).reshape(hh,-1)[:,:w].astype(np.float32); Quartz.CVPixelBufferUnlockBaseAddress(b,1)
    d=(d-d.min())/(d.max()-d.min()+1e-6); im=Image.open(i); Image.fromarray((d*65535).astype(np.uint16)).resize(im.size,Image.BICUBIC).save(o); print('ok',o,w,hh,hex(f))
