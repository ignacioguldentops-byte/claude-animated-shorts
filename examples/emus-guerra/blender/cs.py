import sys,glob,os
from PIL import Image, ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 7
fs=sorted(glob.glob(d+'/*.png'))+sorted(glob.glob(d+'/*.jpg'))
ims=[Image.open(f).convert('RGB') for f in fs]; w,h=ims[0].size
rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*w,rows*h),'black'); D=ImageDraw.Draw(S)
for i,(f,im) in enumerate(zip(fs,ims)):
    x,y=(i%cols)*w,(i//cols)*h; S.paste(im,(x,y)); D.rectangle([x,y,x+60,y+18],fill='black'); D.text((x+3,y+3),os.path.basename(f)[:4],fill='yellow')
S.save(out,quality=90)
