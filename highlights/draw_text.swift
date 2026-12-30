// Draws the text for highlight cards and labels on a Mac whose ffmpeg has no drawtext filter.
// Uses AppKit only (built into macOS). Called by make_highlight.py.
//   swift draw_text.swift card OUT BASE NAME LINE1|SIZE1|Y1|COLOR1[;LINE2|...]
//   swift draw_text.swift label OUT TEXT
// Y is measured from the top, as in ffmpeg drawtext.
import AppKit

let args = CommandLine.arguments
guard args.count >= 4 else { exit(2) }
let mode = args[1], out = args[2]

func anton(_ size: CGFloat) -> NSFont {
    if let url = Bundle.main.executableURL { _ = url }
    let here = URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent()
    let fontURL = here.appendingPathComponent("../thumbs/replay/Anton-Regular.ttf").standardized
    if let descs = CTFontManagerCreateFontDescriptorsFromURL(fontURL as CFURL) as? [CTFontDescriptor], let d = descs.first {
        return CTFontCreateWithFontDescriptor(d, size, nil) as NSFont
    }
    return NSFont.boldSystemFont(ofSize: size)
}

func color(_ hex: String) -> NSColor {
    var h = hex
    if h.hasPrefix("0x") { h.removeFirst(2) }
    if h == "white" { return .white }
    let v = UInt32(h, radix: 16) ?? 0xFFFFFF
    return NSColor(calibratedRed: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}

func save(_ img: NSImage, _ path: String) {
    guard let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
          let data = rep.representation(using: .png, properties: [:]) else { exit(3) }
    try! data.write(to: URL(fileURLWithPath: path))
}

func drawOutlined(_ text: String, size: CGFloat, centerX: CGFloat, top: CGFloat, height: CGFloat, fill: NSColor, stroke: CGFloat) {
    let font = anton(size)
    let para = NSMutableParagraphStyle()
    para.alignment = .center
    let s = NSAttributedString(string: text, attributes: [
        .font: font, .foregroundColor: fill, .strokeColor: NSColor(calibratedRed: 6/255, green: 8/255, blue: 20/255, alpha: 1),
        .strokeWidth: -stroke, .paragraphStyle: para])
    let h = s.size().height
    let y = height - top - h
    s.draw(in: NSRect(x: 0, y: y, width: centerX * 2, height: h + 4))
}

if mode == "card" {
    guard args.count >= 6 else { exit(2) }
    let W: CGFloat = 1280, H: CGFloat = 720
    let img = NSImage(size: NSSize(width: W, height: H))
    img.lockFocus()
    NSColor(calibratedRed: 6/255, green: 8/255, blue: 20/255, alpha: 1).setFill()
    NSRect(x: 0, y: 0, width: W, height: H).fill()
    if args[3] != "-", let bg = NSImage(contentsOfFile: args[3]) {
        let s = max(W / bg.size.width, H / bg.size.height)
        let w = bg.size.width * s, h = bg.size.height * s
        bg.draw(in: NSRect(x: (W - w) / 2, y: (H - h) / 2, width: w, height: h), from: .zero, operation: .sourceOver, fraction: 1)
        NSColor(calibratedRed: 0, green: 0, blue: 0, alpha: 0.5).setFill()
        NSRect(x: 0, y: 0, width: W, height: H).fill()
    }
    if args[4] != "-", let nm = NSImage(contentsOfFile: args[4]) {
        let s = min(360 / nm.size.width, 90 / nm.size.height)
        let w = nm.size.width * s, h = nm.size.height * s
        nm.draw(in: NSRect(x: (W - w) / 2, y: H - 70 - h, width: w, height: h))
    }
    if !args[5].isEmpty {
        for item in args[5].split(separator: ";") {
            let p = item.split(separator: "|", omittingEmptySubsequences: false).map(String.init)
            if p.count == 4, let size = Double(p[1]), let top = Double(p[2]) {
                drawOutlined(p[0], size: CGFloat(size), centerX: W / 2, top: CGFloat(top), height: H, fill: color(p[3]), stroke: size > 50 ? 6 : 4)
            }
        }
    }
    img.unlockFocus()
    save(img, out)
} else if mode == "label" {
    let text = args[3]
    let font = anton(38)
    let size = (text as NSString).size(withAttributes: [.font: font])
    let W = ceil(size.width) + 28, H: CGFloat = 64
    let img = NSImage(size: NSSize(width: W, height: H))
    img.lockFocus()
    NSColor(calibratedRed: 4/255, green: 8/255, blue: 20/255, alpha: 0.75).setFill()
    NSBezierPath(roundedRect: NSRect(x: 0, y: 0, width: W, height: H), xRadius: 14, yRadius: 14).fill()
    (text as NSString).draw(at: NSPoint(x: 14, y: (H - size.height) / 2), withAttributes: [.font: font, .foregroundColor: NSColor.white])
    img.unlockFocus()
    save(img, out)
} else {
    exit(2)
}
