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
    result=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
    if result.returncode:
        raise RuntimeError("Command failed: " + " ".join(cmd) + "\\n" + result.stderr[-5000:])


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

# Premium cinematic outro: no hard white square or oversized button.
from PIL import ImageFont, ImageDraw, ImageFilter
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
regular="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
end=Image.new("RGB",(W,H),(5,10,24))
# Soft blue radial glow behind the product.
glow=Image.new("RGB",(W,H),(5,10,24))
gd=ImageDraw.Draw(glow)
gd.ellipse((110,390,970,1250),fill=(14,58,119))
glow=glow.filter(ImageFilter.GaussianBlur(115))
end=Image.blend(end,glow,.72)
ed=ImageDraw.Draw(end)
f_brand=ImageFont.truetype(font,40)
f_kicker=ImageFont.truetype(font,35)
f_title=ImageFont.truetype(font,66)
f_cta=ImageFont.truetype(font,43)
f_code=ImageFont.truetype(font,34)
ed.rounded_rectangle((65,100,395,166),radius=30,fill=(19,105,220))
ed.text((92,113),"GADGET GLOW",font=f_brand,fill="white")
ed.text((68,280),"YOUR NEXT",font=f_kicker,fill=(117,183,255))
ed.text((68,335),"FAVOURITE GADGET",font=f_title,fill="white")
# Premium product display card with subtle shadow; product itself stays undistorted.
end_product=product.copy()
end_product.thumbnail((650,690))
card=Image.new("RGB",(790,800),(248,250,253))
card.paste(end_product,((790-end_product.width)//2,(800-end_product.height)//2))
mask=Image.new("L",(790,800),0)
ImageDraw.Draw(mask).rounded_rectangle((0,0,789,799),radius=38,fill=255)
shadow=Image.new("RGBA",(850,860),(0,0,0,0))
ImageDraw.Draw(shadow).rounded_rectangle((25,25,815,825),radius=42,fill=(0,0,0,115))
shadow=shadow.filter(ImageFilter.GaussianBlur(22))
end.paste(shadow,(115,535),shadow)
end.paste(card,(145,550),mask)
ed=ImageDraw.Draw(end)
ed.text((68,1450),"DISCOVER IT ON",font=ImageFont.truetype(regular,29),fill=(177,199,228))
ed.text((68,1500),"GADGET GLOW",font=ImageFont.truetype(font,43),fill="white")
ed.rounded_rectangle((65,1610,1015,1765),radius=30,fill=(18,105,225))
ed.text((105,1630),"LINK IN BIO",font=f_cta,fill="white")
ed.text((108,1690),"Search: "+CODE,font=f_code,fill="white")
end.save(TMP/"end.jpg",quality=95)
run(["ffmpeg","-y","-loop","1","-i",str(TMP/"end.jpg"),"-t","2.5","-vf",
     "scale=1188:2112,zoompan=z='min(zoom+0.00045,1.025)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,fade=t=in:st=0:d=0.25,format=yuv420p",
     "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(TMP/"end.mp4")])
clips.append(TMP/"end.mp4")


with open(TMP/"list.txt","w") as f:
    for clip in clips:
        f.write(f"file '{clip.resolve()}'\n")
run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(TMP/"list.txt"),
     "-c","copy","-movflags","+faststart",str(OUT/"gadget-glow-reel.mp4")])
final=OUT/"gadget-glow-reel.mp4"
if not final.exists() or final.stat().st_size < 100000:
    raise RuntimeError("MP4 output missing or unexpectedly small; refusing to report success.")
print(f"Created {final} ({final.stat().st_size} bytes)")
