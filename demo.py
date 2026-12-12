"""Generate an offline editing-style preview with no third-party assets."""
from array import array
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
W, H, FPS, SR = 1080, 1920, 60, 48000


def transients(path):
    samples = array("h", [0]) * round(SR * 4.5)
    for sec, hz, gain, length in [(0, 660, .09, .10), (2, 920, .10, .065), (3.25, 75, .16, .21)]:
        for i in range(round(length * SR)):
            t = i / SR
            v = gain * min(1, t / .003) * math.exp(-6 * t / length) * math.sin(2 * math.pi * hz * t)
            samples[round(sec * SR) + i] = round(32767 * v)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, SR, len(samples), "NONE", "not compressed"))
        out.writeframes(samples.tobytes())


def subtitles(path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00090608,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    pop = r"{\pos(540,1075)\fscx72\fscy72\t(0,67,\fscx109\fscy109)\t(67,200,\fscx100\fscy100)}"
    green, white = r"{\1c&H17FE00&}", r"{\1c&HFFFFFF&}"
    blocks = [
        ("0:00:00.10", "0:00:01.18", "ONE " + green + "CLEAN" + white + " THROW"),
        ("0:00:02.02", "0:00:03.08", "NOW THE " + green + "PAYOFF"),
        ("0:00:03.25", "0:00:04.50", green + "SUBSCRIBE" + white + " FOR MORE"),
    ]
    lines = [f"Dialogue: 0,{a},{b},Main,,0,0,0,,{pop}{text}" for a, b, text in blocks]
    path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def main():
    ff = shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("FFmpeg is not on PATH. See the Windows quickstart.")
    filters = subprocess.check_output([ff, "-hide_banner", "-filters"], encoding="utf-8", errors="replace")
    if not any(len(x.split()) > 1 and x.split()[1] == "ass" for x in filters.splitlines()):
        raise SystemExit("This FFmpeg build is missing libass (the ass filter).")
    output = ROOT / "out" / "style-preview.mp4"
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        subtitles(p / "demo.ass")
        transients(p / "cues.wav")
        z = "1+0.62*pow(max(0,1-on/17),2.7)"
        graph = (
            "[0:v]format=yuv420p,split[h][t];"
            "[h]trim=end_frame=18,setpts=PTS-STARTPTS,"
            f"zoompan=z='{z}':x='(iw-iw/zoom)*.5':y='(ih-ih/zoom)*.5':d=1:s={W}x{H}:fps={FPS},"
            "tmix=frames=3:weights='1 2 4'[o];"
            "[t]trim=start_frame=18,setpts=PTS-STARTPTS[tail];"
            "[o][tail]concat=n=2:v=1:a=0,settb=1/60,setpts=N[opening];"
            "[opening][1:v]concat=n=2:v=1:a=0,setsar=1,ass=demo.ass[v]"
        )
        subprocess.run([
            ff, "-hide_banner", "-loglevel", "error", "-y", "-filter_complex_threads", "1",
            "-f", "lavfi", "-i", f"testsrc2=s={W}x{H}:r={FPS}:d=2",
            "-f", "lavfi", "-i", f"color=c=0x203047:s={W}x{H}:r={FPS}:d=2.5",
            "-i", "cues.wav", "-filter_complex", graph, "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-crf", "22", "-c:a", "aac",
            "-b:a", "128k", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
            "-color_trc", "bt709", "-color_range", "tv",
            "-bsf:v", "h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-movflags", "+faststart+write_colr", str(output)],
            cwd=tmp, check=True)
    print(output)


if __name__ == "__main__":
    main()
