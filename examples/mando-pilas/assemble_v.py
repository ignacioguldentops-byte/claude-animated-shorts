# python3 assemble_v.py <inter.mkv> <mix.wav> <out.mp4> <video bitrate>   (30 fps, 2-pass x264, BT.709, light unsharp mask)
import subprocess, sys, os
src, mix, out, br = [os.path.abspath(p) for p in sys.argv[1:4]] + [sys.argv[4]]
vf = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=3:3:0.35:3:3:0"
kb = int(br.rstrip("k"))
common = ["-c:v", "libx264", "-preset", "slow", "-b:v", br, "-maxrate", f"{int(kb * 1.6)}k", "-bufsize", f"{kb * 3}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-tune", "animation",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-passlogfile", os.path.join(os.path.dirname(out), "x264pass")]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, *common, "-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", mix, "-vf", vf, *common, "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
