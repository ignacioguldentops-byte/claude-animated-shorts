# python3 assemble_y.py <mix.wav> <out.mp4> <video bitrate>   (frames out/full/NNNN.png, 30 fps, 2-pass x264)
import subprocess, sys, os
mix, out, br = sys.argv[1], sys.argv[2], sys.argv[3]
os.chdir("/home/user/cesto/out")
src = ["-framerate", "30", "-i", "/home/user/cesto/out/full/%04d.png"]
vf = "format=yuv420p"
common = ["-c:v", "libx264", "-preset", "slow", "-b:v", br, "-maxrate", str(int(int(br.rstrip("k")) * 1.6)) + "k", "-bufsize", str(int(br.rstrip("k")) * 3) + "k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-tune", "animation"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-vf", vf, *common, "-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-i", mix, "-vf", vf, *common, "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
