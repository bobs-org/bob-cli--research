import AppKit
func ms(_ f: () -> Void) -> Double { let a = DispatchTime.now().uptimeNanoseconds; f(); return Double(DispatchTime.now().uptimeNanoseconds - a) / 1e6 }
func stat(_ n: String, _ x: [Double]) { let s = x.sorted(); func p(_ q: Double) -> String { String(format: "%.2f", s[min(s.count - 1, Int(Double(s.count) * q))]) }
    print("\(n)\tn=\(s.count)\tp50=\(p(0.5))\tp95=\(p(0.95))\tmax=\(p(1))") }
let words = "call the dentist about moving teh appointment to next week and ask whether insurance covers it because the last bill looked wierd please check the kitchen sink before friday and send mom a note about dinner plans we should probably recieve the package tomorrow so leave the porch light on".split(separator: " ").map(String.init)
func draft(_ n: Int, _ seed: Int) -> String { var s = ""; var i = seed; while s.count < n { s += (s.isEmpty ? "" : " ") + words[(i * 7 + i / 3) % words.count]; i += 1 }; return String(s.prefix(n)) }
@MainActor func run() {
    var c: NSSpellChecker!
    print(String(format: "cold NSSpellChecker.shared\t%.1f", ms { c = NSSpellChecker.shared }))
    let tag = NSSpellChecker.uniqueSpellDocumentTag()
    print(String(format: "cold first check\t%.1f", ms { _ = c.check("Fix teh sink", range: NSRange(location: 0, length: 12), types: NSTextCheckingResult.CheckingType.spelling.rawValue, options: nil, inSpellDocumentWithTag: tag, orthography: nil, wordCount: nil) }))
    print(String(format: "cold first guess\t%.1f", ms { _ = c.guesses(forWordRange: NSRange(location: 4, length: 3), in: "Fix teh sink", language: "en_US", inSpellDocumentWithTag: tag) }))
    print("language", c.language(), "auto", c.automaticallyIdentifiesLanguages)
    for n in [40, 120, 400, 1500] {
        var a: [Double] = [], w: [Double] = [], found = 0
        for i in 0..<150 { let d = draft(n, i * 13 + n); let L = (d as NSString).length
            a.append(ms { found += c.check(d, range: NSRange(location: 0, length: L), types: NSTextCheckingResult.CheckingType.spelling.rawValue, options: nil, inSpellDocumentWithTag: tag, orthography: nil, wordCount: nil).count })
            if i < 60 { w.append(ms { var at = 0; while at < L { let r = c.checkSpelling(of: d, startingAt: at, language: "en_US", wrap: false, inSpellDocumentWithTag: tag, wordCount: nil); if r.length == 0 { break }; at = NSMaxRange(r) } }) } }
        stat("check() \(n) chars (found \(found))", a); stat("checkSpelling loop \(n) chars", w) }
    var g: [Double] = [], k: [Double] = []
    for m in ["teh", "recieve", "wierd", "seperate", "definately", "occured", "untill", "tommorow", "adress", "begining", "calender", "goverment", "neccessary", "wich", "becuase", "freind", "beleive", "acheive", "enviroment", "garantee"] {
        let s = "please \(m) now"; let r = (s as NSString).range(of: m)
        g.append(ms { _ = c.guesses(forWordRange: r, in: s, language: "en_US", inSpellDocumentWithTag: tag) })
        k.append(ms { _ = c.correction(forWordRange: r, in: s, language: "en_US", inSpellDocumentWithTag: tag) }) }
    stat("guesses()", g); stat("correction()", k)
    var q: [Double] = []
    for i in 0..<60 { let d = draft(120, i * 31 + 5); let a = DispatchTime.now().uptimeNanoseconds; var done = false
        c.requestChecking(of: d, range: NSRange(location: 0, length: (d as NSString).length), types: NSTextCheckingResult.CheckingType.spelling.rawValue, options: nil, inSpellDocumentWithTag: tag) { _, _, _, _ in DispatchQueue.main.async { q.append(Double(DispatchTime.now().uptimeNanoseconds - a) / 1e6); done = true } }
        while !done { RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.01)) } }
    stat("requestChecking 120 chars, main-queue round trip", q)
    print(String(format: "setIgnoredWords 2000\t%.2f", ms { c.setIgnoredWords((0..<2000).map { "zq\($0)x" }, inSpellDocumentWithTag: tag) }))
    var a: [Double] = []; for i in 0..<100 { let d = draft(120, i * 17 + 3); a.append(ms { _ = c.check(d, range: NSRange(location: 0, length: (d as NSString).length), types: NSTextCheckingResult.CheckingType.spelling.rawValue, options: nil, inSpellDocumentWithTag: tag, orthography: nil, wordCount: nil) }) }
    stat("check() 120 chars with 2000 ignored words", a)
    c.closeSpellDocument(withTag: tag)
}
MainActor.assumeIsolated { run() }
