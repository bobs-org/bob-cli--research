import AppKit
import SwiftUI
final class Box: ObservableObject { @Published var text = AttributedString(""); @Published var sel = AttributedTextSelection() }
struct V: View { @ObservedObject var b: Box
    var body: some View { TextEditor(text: $b.text, selection: $b.sel).font(.system(.body, design: .monospaced)).textEditorStyle(.plain).autocorrectionDisabled(true).frame(width: 560, height: 24).padding(8).background(Color(nsColor: .textBackgroundColor)) } }
func find(_ v: NSView?) -> NSTextView? { guard let v else { return nil }; if let t = v as? NSTextView { return t }
    for s in v.subviews { if let t = find(s) { return t } }; return nil }
func spin(_ s: Double) { RunLoop.main.run(until: Date().addingTimeInterval(s)) }
func snap(_ v: NSView, _ n: String) { v.layoutSubtreeIfNeeded(); let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(v.bounds.width * 2), pixelsHigh: Int(v.bounds.height * 2), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!; rep.size = v.bounds.size; v.cacheDisplay(in: v.bounds, to: rep); try? rep.representation(using: .png, properties: [:])?.write(to: URL(fileURLWithPath: n)) }
func dump(_ t: NSTextView) -> [String] { var o: [String] = []; t.textStorage?.enumerateAttributes(in: NSRange(location: 0, length: t.string.utf16.count)) { a, r, _ in
    let u = a.filter { $0.key.rawValue.lowercased().contains("underline") }; if !u.isEmpty { o.append("\((t.string as NSString).substring(with: r)): \(u.map { "\($0.key.rawValue)=\($0.value)" })") } }; return o }
let draft = "Ask teh dentist abuot the crown @sase#Dev %p1 #bug bob_sync "
@main struct M { @MainActor static func main() {
    NSApplication.shared.setActivationPolicy(.accessory)
    let b = Box(); let w = NSPanel(contentRect: NSRect(x: -5000, y: -5000, width: 580, height: 44), styleMask: [.titled, .nonactivatingPanel], backing: .buffered, defer: false)
    w.alphaValue = 0; w.contentView = NSHostingView(rootView: V(b: b)); w.orderBack(nil); spin(0.3)
    let t = find(w.contentView)!; w.makeFirstResponder(t); t.insertText(draft, replacementRange: NSRange(location: NSNotFound, length: 0)); spin(0.2)
    func paint(_ own: [String]) { b.text.transform(updating: &b.sel) { s in
        s.foregroundColor = nil; s.swiftUI.underlineStyle = nil
        for (x, c) in [("@sase", Color.blue), ("#Dev", .teal), ("%p1", .orange), ("#bug", .purple)] { if let r = s.range(of: x) { s[r].foregroundColor = c } }
        for x in own { if let r = s.range(of: x) { s[r].swiftUI.underlineStyle = Text.LineStyle(pattern: .dot, color: .red) } } } }
    var tm: [[Double]] = [[], []]
    for i in 0..<240 { let k = i % 2; let a = DispatchTime.now().uptimeNanoseconds; paint(k == 0 ? ["teh", "abuot"] : []); w.contentView!.layoutSubtreeIfNeeded(); w.contentView!.displayIfNeeded(); let e = Double(DispatchTime.now().uptimeNanoseconds - a) / 1e6; if i >= 40 { tm[k].append(e) }
        if i == 100 || i == 101 { print("drawn state i=\(i) want marks \(k == 0):", dump(t).count) }; spin(0.004) }
    for (n, x) in zip(["with drawn marks", "without"], tm) { let s = x.sorted(); print("paint+layout+display", n, "n", s.count, "p50", s[s.count / 2], "p95", s[s.count * 95 / 100]) }
    paint(["teh", "abuot"]); spin(0.1); print("marks", dump(t).count, "caret", t.selectedRange()); paint([]); spin(0.1); print("cleared", dump(t).count)
    paint(["abuot"]); spin(0.1); let r = (t.string as NSString).range(of: "abuot"); t.insertText("about", replacementRange: r); spin(0.1); print("fixed:", String(b.text.characters)); t.undoManager?.undo(); spin(0.1); print("undo:", t.string)
    exit(0) } }
