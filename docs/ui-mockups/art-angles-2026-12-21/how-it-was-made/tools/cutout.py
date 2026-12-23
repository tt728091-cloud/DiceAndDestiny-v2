"""cutout.py in.png out.png ... : macOS Vision foreground mask, on this Mac only."""
import sys,Vision,Quartz
from Foundation import NSURL
ctx=Quartz.CIContext.context(); cs=Quartz.CGColorSpaceCreateWithName(Quartz.kCGColorSpaceSRGB)
a=sys.argv[1:]
for i,o in zip(a[::2],a[1::2]):
    ci=Quartz.CIImage.imageWithContentsOfURL_(NSURL.fileURLWithPath_(i)); h=Vision.VNImageRequestHandler.alloc().initWithCIImage_options_(ci,{})
    r=Vision.VNGenerateForegroundInstanceMaskRequest.alloc().init(); ok,e=h.performRequests_error_([r],None)
    if not ok or not r.results(): print('none',i,e); continue
    x=r.results()[0]; b,e=x.generateMaskedImageOfInstances_fromRequestHandler_croppedToInstancesExtent_error_(x.allInstances(),h,False,None)
    ctx.writePNGRepresentationOfImage_toURL_format_colorSpace_options_error_(Quartz.CIImage.imageWithCVPixelBuffer_(b),NSURL.fileURLWithPath_(o),Quartz.kCIFormatRGBA8,cs,{},None); print('ok',o,x.allInstances().count())
