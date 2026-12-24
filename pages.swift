// Render every page of a PDF to PNG for the site's reader.  usage: pages in.pdf outdir width
import PDFKit
import AppKit
let a = CommandLine.arguments, n = PDFDocument(url: URL(fileURLWithPath: a[1]))!.pageCount, W = Int(a[3])!
DispatchQueue.concurrentPerform(iterations: 4) { k in
  let d = PDFDocument(url: URL(fileURLWithPath: a[1]))!
  for i in stride(from: k, to: n, by: 4) { autoreleasepool {
    let p = d.page(at: i)!, b = p.bounds(for: .mediaBox), z = CGFloat(W)/b.width, H = Int((b.height*z).rounded())
    let c = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    c.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1)); c.fill(CGRect(x: 0, y: 0, width: W, height: H)); c.scaleBy(x: z, y: z); p.draw(with: .mediaBox, to: c)
    try! NSBitmapImageRep(cgImage: c.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: String(format: "%@/%03d.png", a[2], i+1))) } }
}
print(n)
