import AppKit
import CoreGraphics
import Foundation

// NSWorkspace affects the active macOS Space of each connected display.
let args = CommandLine.arguments
guard args.count >= 2 else { exit(2) }
let desktop = NSWorkspace.shared
let screens = NSScreen.screens
func screenKey(_ s: NSScreen) -> String {
    let number = s.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as! NSNumber
    if let id = CGDisplayCreateUUIDFromDisplayID(number.uint32Value)?.takeRetainedValue() {
        return CFUUIDCreateString(nil, id) as String
    }
    return s.localizedName
}
func current(_ s: NSScreen) -> String? {
    return desktop.desktopImageURL(for: s)?.standardizedFileURL.path
}
guard !screens.isEmpty else { exit(3) }
if args[1] == "read" {
    var state = [String:String]()
    for s in screens {
        guard let before = current(s) else { exit(4) }
        state[screenKey(s)] = before
    }
    FileHandle.standardOutput.write(try JSONEncoder().encode(state))
} else if args[1] == "set", args.count == 4 {
    let key = args[2], path = args[3]
    guard let s = screens.first(where: { screenKey($0) == key }),
          FileManager.default.fileExists(atPath:path),
          NSImage(contentsOfFile:path)?.isValid == true else { exit(5) }
    try desktop.setDesktopImageURL(URL(fileURLWithPath:path), for:s,
                                  options:desktop.desktopImageOptions(for:s) ?? [:])
    for _ in 0..<15 {
        if current(s) == path { exit(0) }
        Thread.sleep(forTimeInterval:0.2)
    }
    exit(6)
} else { exit(2) }
