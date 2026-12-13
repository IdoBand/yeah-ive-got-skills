import AVFoundation
import Foundation
import ScreenCaptureKit

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

@available(macOS 15.0, *)
final class Recording: NSObject, SCRecordingOutputDelegate {
    func recordingOutputDidStartRecording(_ output: SCRecordingOutput) {
        print("Recording selected window")
    }

    func recordingOutputDidFinishRecording(_ output: SCRecordingOutput) {
        exit(0)
    }

    func recordingOutput(_ output: SCRecordingOutput, didFailWithError error: Error) {
        fail(error.localizedDescription)
    }
}

if #available(macOS 15.0, *) {
    let args = CommandLine.arguments
    guard args.count == 4, let seconds = Double(args[2]), seconds > 0 else {
        fail("Expected a window title, duration and destination.")
    }
    let delegate = Recording()
    Task {
        do {
            let content = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
            let matches = content.windows.filter {
                $0.windowLayer == 0 && ($0.title ?? "").localizedCaseInsensitiveContains(args[1])
            }
            guard matches.count == 1, let window = matches.first else {
                fail("Found \(matches.count) windows. Specify a unique visible window title.")
            }
            let filter = SCContentFilter(desktopIndependentWindow: window)
            let config = SCStreamConfiguration()
            config.width = Int(window.frame.width / 2) * 2
            config.height = Int(window.frame.height / 2) * 2
            config.minimumFrameInterval = CMTime(value: 1, timescale: 30)
            config.capturesAudio = false
            let stream = SCStream(filter: filter, configuration: config, delegate: nil)
            let settings = SCRecordingOutputConfiguration()
            settings.outputURL = URL(fileURLWithPath: args[3])
            settings.outputFileType = .mp4
            let output = SCRecordingOutput(configuration: settings, delegate: delegate)
            try stream.addRecordingOutput(output)
            try await stream.startCapture()
            try await Task.sleep(for: .seconds(seconds))
            try await stream.stopCapture()
            // Keep delegates alive until the recording completion callback finalizes the file.
            try await Task.sleep(for: .seconds(10))
            withExtendedLifetime((stream, output, delegate)) {
                fail("Recording did not finish in time.")
            }
        } catch {
            fail("Check Screen Recording permission. \(error.localizedDescription)")
        }
    }
    dispatchMain()
} else {
    fail("Window capture requires macOS 15 or later.")
}
