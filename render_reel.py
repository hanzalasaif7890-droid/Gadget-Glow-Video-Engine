import os, subprocess, requests
from PIL import Image, ImageOps, ImageDraw, ImageFont

W,H,FPS,DURATION=1080,1920,30,12
title=os.getenv("PRODUCT_TITLE","Featured Gadget").strip()
code=os.getenv("PRODUCT_CODE","GG000000").strip()
offer=os.getenv("OFFER_TEXT","").strip()
image_url=os.environ["IMAGE_URL"]
voice_url=os.getenv("VOICE_URL","").strip()
os.makedirs("output",exist_ok=True)
res=requests.get(image_url,timeout=30); res.raise_for_status()
open("product_image","wb").write(res.content)
im=Image.open("product_image").convert("RGB")
im=ImageOps.fit(im,(W,1120),method=Image.Resampling.LANCZOS)
canvas=Image.new("RGB",(W,H),(12,17,32)); canvas.paste(im,(0,330))
d=ImageDraw.Draw(canvas)
fp="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
large=ImageFont.truetype(fp,64); medium=ImageFont.truetype(fp,42)
def lines(txt,font,maxw):
    out=[]; cur=""
    for word in txt.split():
        test=(cur+" "+word).strip()
        if d.textbbox((0,0),test,font=font)[2]<=maxw: cur=test
        else:
            if cur: out.append(cur)
            cur=word
    if cur: out.append(cur)
    return out
y=70
for line in lines(title,large,960)[:3]:
    d.text((60,y),line,font=large,fill="white",stroke_width=2,stroke_fill="#111111"); y+=82
if offer:
    d.rounded_rectangle((55,1500,1025,1610),radius=25,fill="#ffc247")
    for i,line in enumerate(lines(offer,medium,880)[:2]):
        d.text((85,1515+i*48),line,font=medium,fill="#151515")
d.rounded_rectangle((55,1660,1025,1845),radius=28,fill="#1769d2")
d.text((90,1680),"GADGET GLOW  |  LINK IN BIO",font=medium,fill="white")
d.text((90,1750),"Search code: "+code,font=medium,fill="white")
canvas.save("base.png")
cmd=["ffmpeg","-y","-loop","1","-i","base.png"]
if voice_url:
    aud=requests.get(voice_url,timeout=30); aud.raise_for_status()
    open("voice_audio","wb").write(aud.content); cmd+=["-i","voice_audio"]
cmd+=["-t",str(DURATION),"-vf",
"scale=1188:2112,zoompan=z='min(zoom+0.001,1.08)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',fps=30,scale=1080:1920,format=yuv420p",
"-c:v","libx264","-preset","veryfast","-r",str(FPS),"-pix_fmt","yuv420p"]
if voice_url: cmd+=["-map","0:v:0","-map","1:a:0","-c:a","aac","-shortest"]
else: cmd+=["-an"]
cmd+=["output/gadget-glow-reel.mp4"]
subprocess.run(cmd,check=True)
print("Created output/gadget-glow-reel.mp4")
