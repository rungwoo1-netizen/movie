import AVFoundation
import AppKit
let a=CommandLine.arguments; let dir=a[1], n=Int(a[3])!, sub=6, W=1280,H=720
let u=URL(fileURLWithPath:a[2]); try? FileManager.default.removeItem(at:u)
let w=try! AVAssetWriter(outputURL:u,fileType:.mp4)
let i=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:12_000_000]])
i.mediaTimeScale=24
let ad=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:i,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H])
w.add(i);w.startWriting();w.startSession(atSourceTime:.zero)
let cs=CGColorSpace(name:CGColorSpace.sRGB)!; let bi=CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue
for f in 1...n{ autoreleasepool{
 var acc=[UInt32](repeating:0,count:W*H*4)
 for s in 0..<sub{ let c=NSBitmapImageRep(data:try! Data(contentsOf:URL(fileURLWithPath:String(format:"%@/%04d_%d.jpg",dir,f,s))))!.cgImage!
  var b=[UInt8](repeating:0,count:W*H*4); b.withUnsafeMutableBytes{p in let x=CGContext(data:p.baseAddress,width:W,height:H,bitsPerComponent:8,bytesPerRow:W*4,space:cs,bitmapInfo:bi)!;x.draw(c,in:CGRect(x:0,y:0,width:W,height:H))}
  for k in 0..<W*H*4{acc[k] &+= UInt32(b[k])}}
 var pb:CVPixelBuffer?; CVPixelBufferCreate(nil,W,H,kCVPixelFormatType_32BGRA,nil,&pb); CVPixelBufferLockBaseAddress(pb!,[]); let q=CVPixelBufferGetBaseAddress(pb!)!.assumingMemoryBound(to:UInt8.self),bpr=CVPixelBufferGetBytesPerRow(pb!)
 for y in 0..<H{for x in 0..<W*4{q[y*bpr+x]=UInt8(acc[y*W*4+x]/UInt32(sub))}}
 CVPixelBufferUnlockBaseAddress(pb!,[]); while !i.isReadyForMoreMediaData{usleep(2000)}; ad.append(pb!,withPresentationTime:CMTime(value:Int64(f-1),timescale:24)) }}
i.markAsFinished(); w.endSession(atSourceTime:CMTime(value:Int64(n),timescale:24)); let sm=DispatchSemaphore(value:0); w.finishWriting{sm.signal()}; sm.wait()
