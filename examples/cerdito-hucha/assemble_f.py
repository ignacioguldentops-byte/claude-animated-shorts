# python3 assemble_f.py <mix.wav> <out.mp4> <video bitrate>   (frames out/full/NNNN.png, 30 fps, 2-pass x264, BT.709)
import subprocess, sys, os
mix, out, br = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
src = ["-framerate", "30", "-i", "full/%04d.png"]
vf = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
kb = int(br.rstrip("k"))
common = ["-c:v", "libx264", "-preset", "slow", "-b:v", br, "-maxrate", f"{int(kb * 1.6)}k", "-bufsize", f"{kb * 3}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-tune", "animation",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-vf", vf, *common, "-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-i", mix, "-vf", vf, *common, "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
