import os, subprocess, requests
from PIL import Image
from pathlib import Path

W,H,FPS=1080,1920,30
TITLE=os.getenv("PRODUCT_TITLE","Featured Gadget").strip()
CODE=os.getenv("PRODUCT_CODE","GG000000").strip()
IMAGE_URL=os.environ["IMAGE_URL"]
OUT=Path("output"); OUT.mkdir(exist_ok=True)
TMP=Path("tmp"); TMP.mkdir(exist_ok=True)

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def download(url,path):
    r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=90,allow_redirects=True)
    r.raise_for_status()
    if len(r.content)<50000: raise RuntimeError("Stock footage download was unexpectedly small.")
    path.write_bytes(r.content)

# Pexels free stock footage: lifestyle context only, not represented as boAt product footage.
pexels_ids=[8513140,6686347,7884038]
clips=[]
for idx,vid in enumerate(pexels_ids,1):
    raw=TMP/f"lifestyle_{idx}.mp4"
    download(f"https://www.pexels.com/download/video/{vid}/",raw)
    # Center crop to 9:16, add cinematic grade and smooth motion.
    processed=TMP/f"life_{idx}.mp4"
    run(["ffmpeg","-y","-i",str(raw),"-t","2.5","-vf",
         "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
         "eq=contrast=1.06:saturation=1.08:brightness=-0.02,"
         "fade=t=in:st=0:d=0.18,fade=t=out:st=2.25:d=0.25,setsar=1",
         "-an","-r",str(FPS),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(processed)])
    clips.append(processed)

# Download and prepare the actual product image separately from lifestyle footage.
download(IMAGE_URL,TMP/"product_source")
product=Image.open(TMP/"product_source").convert("RGB")
product.thumbnail((860,1050))
bg=Image.new("RGB",(W,H),(7,13,29))
# Fill product reveal with clean premium dark backdrop and soft blue halo.
halo=Image.new("RGB",(W,H),(7,13,29))
from PIL import ImageDraw, ImageFilter
hd=ImageDraw.Draw(halo); hd.ellipse((140,360,940,1160),fill=(13,52,105))
halo=halo.filter(ImageFilter.GaussianBlur(100)); bg=Image.blend(bg,halo,.7)
d=ImageDraw.Draw(bg)
d.text((70,150),"THE SOUND OF",fill=(112,180,255))
d.text((70,225),"YOUR EVERYDAY",fill="white")
bg.paste(product,((W-product.width)//2,520))
d=ImageDraw.Draw(bg)
d.text((70,1540),TITLE,fill="white")
bg.save(TMP/"product_reveal.jpg",quality=94)
run(["ffmpeg","-y","-loop","1","-i",str(TMP/"product_reveal.jpg"),"-t","2.5","-vf",
     "scale=1188:2112,zoompan=z='min(zoom+0.0007,1.05)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p",
     "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(TMP/"product.mp4")])
clips.append(TMP/"product.mp4")

# Branded end card with product code, product remains visible.
end=Image.new("RGB",(W,H),(7,13,29)); ed=ImageDraw.Draw(end)
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
from PIL import ImageFont
ed.text((70,180),"GADGET GLOW",font=ImageFont.truetype(font,54),fill=(255,255,255))
ed.text((70,330),"FIND YOUR",font=ImageFont.truetype(font,50),fill=(112,180,255))
ed.text((70,400),"NEXT GADGET",font=ImageFont.truetype(font,76),fill="white")
end_product=product.copy(); end_product.thumbnail((680,640))
end.paste(end_product,((W-end_product.width)//2,650))
ed=ImageDraw.Draw(end)
ed.rounded_rectangle((65,1390,1015,1665),radius=42,fill=(18,105,225))
ed.text((110,1450),"LINK IN BIO",font=ImageFont.truetype(font,76),fill="white")
ed.text((112,1560),"Search: "+CODE,font=ImageFont.truetype(font,50),fill="white")
end.save(TMP/"end.jpg",quality=94)
run(["ffmpeg","-y","-loop","1","-i",str(TMP/"end.jpg"),"-t","2","-vf",
     "scale=1188:2112,zoompan=z='min(zoom+0.0005,1.035)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,format=yuv420p",
     "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(TMP/"end.mp4")])
clips.append(TMP/"end.mp4")

with open(TMP/"list.txt","w") as f:
    for p in clips: f.write(f"file '{p.resolve()}'\n")
run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(TMP/"list.txt"),"-c","copy",
     "-movflags","+faststart",str(OUT/"gadget-glow-reel.mp4")])
print("Created 12-second lifestyle product ad with Pexels stock footage and branded product reveal.")
