# python3 assemble_y.py <mix.wav> <out.mp4> <video bitrate> [first last]   (frames out/full/NNNN.jpg, 30 fps, 2-pass x264)
# Grade for phones and re-encoding platforms: a little more saturation and contrast, a light unsharp mask, BT.709 tagged.
import subprocess, sys, os
mix, out, br = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]   # absolute: the script changes folder below
os.chdir("/home/user/laponia/out")
src = ["-framerate", "30"] + (["-start_number", sys.argv[4]] if len(sys.argv) > 4 else []) + ["-i", "/home/user/laponia/out/full/%04d.jpg"] + (["-frames:v", str(int(sys.argv[5]) - int(sys.argv[4]) + 1)] if len(sys.argv) > 5 else [])
vf = "eq=saturation=1.06:contrast=1.02,unsharp=5:5:0.55:5:5:0.0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
kb = int(br.rstrip("k"))
common = ["-c:v", "libx264", "-preset", "slow", "-b:v", br, "-maxrate", f"{int(kb * 1.6)}k", "-bufsize", f"{kb * 3}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-tune", "animation",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-vf", vf, *common, "-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-i", mix, "-vf", vf, *common, "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
