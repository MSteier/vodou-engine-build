"""Prove the engine plays MP4: make a short video, then play it.

Also plays a WebM video, which the standard engine supports. If WebM fails
too, the problem is the test or the machine, not the MP4 codecs.

Usage: verify_engine.py            expects MP4 to work (our engine)
       verify_engine.py --stock    expects MP4 NOT to work (standard engine)
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import imageio_ffmpeg
from PyQt6.QtCore import QTimer, QUrl
from PyQt6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineSettings, qWebEngineChromiumVersion,
    qWebEngineVersion,
)
from PyQt6.QtWidgets import QApplication

PAGE = """<!doctype html>
<video id="mp4" muted autoplay src="t.mp4"></video>
<video id="webm" muted autoplay src="t.webm"></video>
"""
PROBE = """JSON.stringify((() => {
  const can = t => document.createElement('video').canPlayType(t);
  const state = id => {
    const v = document.getElementById(id);
    return {time: v.currentTime, width: v.videoWidth,
            error: v.error ? v.error.code : null};
  };
  return {h264: can('video/mp4; codecs="avc1.42E01E"'),
          aac: can('audio/mp4; codecs="mp4a.40.2"'),
          hevc: can('video/mp4; codecs="hvc1.1.6.L93.B0"'),
          mp4: state('mp4'), webm: state('webm')};
})())"""


def make_videos(folder: Path) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    source = ["-f", "lavfi", "-i", "testsrc=size=320x240:rate=15:duration=4",
              "-f", "lavfi", "-i", "sine=duration=4"]
    for name, codecs in {
        "t.mp4": ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac"],
        "t.webm": ["-c:v", "libvpx-vp9", "-c:a", "libopus"],
    }.items():
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", *source, *codecs,
                        str(folder / name)], check=True)


def played(video: dict) -> bool:
    return (video["error"] is None and video["width"] == 320
            and video["time"] > 0.5)


def main() -> int:
    expect_mp4 = "--stock" not in sys.argv
    print("Engine", qWebEngineVersion(), "Chromium", qWebEngineChromiumVersion())
    app = QApplication(sys.argv[:1])
    result: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        make_videos(folder)
        (folder / "index.html").write_text(PAGE, encoding="utf-8")
        page = QWebEnginePage()
        page.settings().setAttribute(
            QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)

        def check(text) -> None:
            if text:
                result.update(json.loads(text))
                mp4_settled = played(result["mp4"]) or result["mp4"]["error"]
                if played(result["webm"]) and mp4_settled:
                    app.quit()

        timer = QTimer()
        timer.timeout.connect(lambda: page.runJavaScript(PROBE, check))
        page.loadFinished.connect(lambda ok: timer.start(500))
        QTimer.singleShot(60_000, app.quit)
        page.load(QUrl.fromLocalFile(str(folder / "index.html")))
        app.exec()
        timer.stop()
        del page
        app.processEvents()

    print(json.dumps(result, indent=2))
    if not result or not played(result["webm"]):
        print("TEST PROBLEM: the WebM control video did not play")
        return 2
    mp4 = played(result["mp4"]) and bool(result["h264"]) and bool(result["aac"])
    print("MP4 playback:", "WORKS" if mp4 else "does not work")
    return 0 if mp4 == expect_mp4 else 1


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)  # Skip Qt's shutdown order, which does not matter here.
