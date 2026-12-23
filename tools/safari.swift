// Runs tools/audit.js in WebKit, the engine Safari uses, and reports script errors and blocked files.
//   1. Start "zamn-strict" from .claude/launch.json
//   2. swiftc -O tools/safari.swift -o <temp folder>/safari
//   3. <temp folder>/safari audit 375 812 dark          one size and theme, all pages
//      <temp folder>/safari errors                      open every page on its own and list errors
//      <temp folder>/safari shot demo 1280 2300 light out.png
import AppKit
import WebKit

let base = ProcessInfo.processInfo.environment["BASE"] ?? "http://localhost:4175/"
let args = Array(CommandLine.arguments.dropFirst())
let here = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
let audit = try! String(contentsOf: here.appendingPathComponent("tools/audit.js"), encoding: .utf8)
let watch = """
window.__bad = [];
addEventListener('error', (e) => __bad.push(e.message ? 'error: ' + e.message : 'did not load: ' + (e.target.src || e.target.href)), true);
addEventListener('unhandledrejection', (e) => __bad.push('error: ' + e.reason));
addEventListener('securitypolicyviolation', (e) => __bad.push('blocked by the headers: ' + e.violatedDirective + ' ' + e.blockedURI));
"""

final class Runner: NSObject, WKNavigationDelegate {
    var web: WKWebView!
    var window: NSWindow!
    var done: CheckedContinuation<Void, Never>?

    @MainActor func open(_ w: Double, _ h: Double, dark: Bool) {
        let c = WKWebViewConfiguration()
        c.websiteDataStore = .nonPersistent()
        c.userContentController.addUserScript(WKUserScript(source: watch, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let r = NSRect(x: 0, y: 0, width: w, height: h)
        web = WKWebView(frame: r, configuration: c)
        web.navigationDelegate = self
        web.setValue(false, forKey: "windowOcclusionDetectionEnabled")   // keep drawing although nobody sees the window
        window = NSWindow(contentRect: r, styleMask: [.borderless], backing: .buffered, defer: false)
        window.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
        window.contentView = web
        window.setFrameOrigin(NSPoint(x: -20000, y: 0))
        window.orderFrontRegardless()
    }
    @MainActor func load(_ page: String) async {
        await withCheckedContinuation { c in
            done = c
            web.load(URLRequest(url: URL(string: base + page.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed)! + ".html")!))
        }
    }
    func webView(_ w: WKWebView, didFinish n: WKNavigation!) { done?.resume(); done = nil }
    func webView(_ w: WKWebView, didFail n: WKNavigation!, withError e: Error) { print("failed", e.localizedDescription); done?.resume(); done = nil }
    func webView(_ w: WKWebView, didFailProvisionalNavigation n: WKNavigation!, withError e: Error) { print("failed", e.localizedDescription); done?.resume(); done = nil }

    @MainActor func js(_ s: String) async -> Any? {
        do { return try await web.callAsyncJavaScript(s, arguments: [:], in: nil, contentWorld: .page) } catch { print("script failed:", error); return nil }
    }
    @MainActor func go() async {
        if args.first == "audit", args.count > 3 {
            open(1500, 1000, dark: false)
            await load("404")
            _ = try? await web.evaluateJavaScript(audit)
            let out = await js("return zamnAudit.group(await zamnAudit.run({ width: \(args[1]), height: \(args[2]), theme: '\(args[3])', focus: false })).join('\\n')")
            print("Safari \(args[1])x\(args[2]) \(args[3])\n\(out ?? "no result")")
        } else if args.first == "errors" {
            open(1280, 800, dark: false)
            let list = try! FileManager.default.contentsOfDirectory(atPath: here.appendingPathComponent("site").path).filter { $0.hasSuffix(".html") }.map { String($0.dropLast(5)) }.sorted() + ["blog/build-vs-ready-lms-platform", "blog/ai-app-builders-security-risks"]
            for p in list {
                await load(p)
                try? await Task.sleep(nanoseconds: p == "demo" ? 6_000_000_000 : 250_000_000)
                let bad = await js("return [...new Set(__bad)].join(' ; ')") as? String ?? "no answer"
                if !bad.isEmpty { print("\(p): \(bad)") }
            }
            print("\(list.count) pages opened in the Safari engine")
        } else if args.first == "shot", args.count > 5 {
            open(Double(args[2])!, Double(args[3])!, dark: args[4] == "dark")
            await load(args[1])
            try? await Task.sleep(nanoseconds: 5_000_000_000)
            print(await js("const f = document.querySelector('.cal-box iframe'); return f ? 'calendar shown: ' + f.classList.contains('is-ready') + ', height sent by Calendly: ' + (document.querySelector('.cal-box').style.height || 'none') : ''") ?? "")
            let img = try! await web.takeSnapshot(configuration: nil)
            let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
            try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[5]))
        } else { print("see the top of tools/safari.swift") }
        exit(0)
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let runner = Runner()
Task { @MainActor in await runner.go() }
app.run()
