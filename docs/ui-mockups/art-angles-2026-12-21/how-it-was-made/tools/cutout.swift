import Foundation; import Vision; import CoreImage; import AppKit
let a=CommandLine.arguments; let ctx=CIContext()
for i in stride(from:1,to:a.count-1,by:2){
  let u=URL(fileURLWithPath:a[i]); guard let ci=CIImage(contentsOf:u) else {print("bad",a[i]);continue}
  let h=VNImageRequestHandler(ciImage:ci); let r=VNGenerateForegroundInstanceMaskRequest(); try h.perform([r])
  guard let o=r.results?.first else {print("none",a[i]);continue}
  let b=try o.generateMaskedImage(ofInstances:o.allInstances,from:h,croppedToInstancesExtent:false)
  let out=CIImage(cvPixelBuffer:b); try ctx.writePNGRepresentation(of:out,to:URL(fileURLWithPath:a[i+1]),format:.RGBA8,colorSpace:CGColorSpace(name:CGColorSpace.sRGB)!)
  print("ok",a[i+1],o.allInstances.count)
}
