import os, subprocess, requests
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DURATION = 4
title = os.getenv("PRODUCT_TITLE", "Featured Gadget").strip()
code = os.getenv("PRODUCT_CODE", "GG000000").strip()
offer = os.getenv("OFFER_TEXT", "").strip()
image_url = os.environ["IMAGE_URL"]
voice_url = os.getenv("VOICE_URL", "").strip()
os.makedirs("output", exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def gradient():
    im = Image.new("RGB", (W,H))
    p = im.load()
    top=(7,13,29); bottom=(13,35,70)
    for y in range(H):
        t=y/(H-1)
        c=tuple(int(top[i]*(1-t)+bottom[i]*t) for i in range(3))
        for x in range(W): p[x,y]=c
    return im

def fit_text(draw, text, fnt, max_width):
    words=text.split(); lines=[]; line=""
    for word in words:
        trial=(line+" "+word).strip()
        if draw.textbbox((0,0),trial,font=fnt)[2] <= max_width: line=trial
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    return lines

def draw_glow(draw):
    draw.ellipse((760,-220,1320,340), fill=(14,67,130))
    draw.ellipse((-300,1370,360,2030), fill=(10,48,100))

def make_scene(path, mode, product):
    canvas=gradient()
    d=ImageDraw.Draw(canvas)
    draw_glow(d)
    d.rounded_rectangle((58,60,390,126),radius=28,fill=(19,105,220))
    d.text((84,73),"GADGET GLOW",font=font(30),fill="white")
    if mode=="intro":
        d.text((64,330),"MEET YOUR",font=font(54),fill=(119,184,255))
        y=425
        for line in fit_text(d,title,font(86),950)[:3]:
            d.text((58,y),line,font=font(86),fill="white",stroke_width=1,stroke_fill=(5,10,20))
            y+=105
        d.text((64,850),"Your everyday audio companion.",font=font(37,False),fill=(207,222,244))
        if product: canvas=place_product(canvas,product,(100,1050,880,650))
    elif mode=="hero":
        d.text((60,250),"MADE FOR YOUR",font=font(42),fill=(119,184,255))
        d.text((60,315),"EVERYDAY",font=font(76),fill="white")
        canvas=place_product(canvas,product,(80,500,920,900))
        d=ImageDraw.Draw(canvas)
        if offer:
            d.rounded_rectangle((65,1450,1015,1585),radius=28,fill=(255,191,64))
            yy=1470
            for line in fit_text(d,offer,font(34),850)[:2]:
                d.text((100,yy),line,font=font(34),fill=(18,24,35)); yy+=44
        else:
            d.text((65,1490),"A closer look at",font=font(36,False),fill=(190,211,239))
            d.text((65,1540),title,font=font(44),fill="white")
    else:
        d.text((62,245),"GET YOUR",font=font(52),fill=(119,184,255))
        for j,line in enumerate(fit_text(d,title,font(70),950)[:2]):
            d.text((62,315+j*82),line,font=font(70),fill="white")
        canvas=place_product(canvas,product,(235,560,610,500))
        d=ImageDraw.Draw(canvas)
        d.rounded_rectangle((60,1190,1020,1480),radius=42,fill=(18,105,225))
        d.text((105,1235),"LINK IN BIO",font=font(72),fill="white")
        d.text((108,1340),"Search: "+code,font=font(48),fill="white")
        d.text((65,1580),"GADGET GLOW",font=font(55),fill="white")
        d.text((68,1655),"Smart finds. Better everyday.",font=font(31,False),fill=(190,211,239))
    canvas.save(path,quality=95)

def place_product(canvas, product, rect):
    x,y,w,h=rect
    card=Image.new("RGB",(w,h),(255,255,255))
    thumb=ImageOps.contain(product,(w-70,h-70),method=Image.Resampling.LANCZOS)
    card.paste(thumb,((w-thumb.width)//2,(h-thumb.height)//2))
    mask=Image.new("L",(w,h),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=36,fill=255)
    canvas.paste(card,(x,y),mask)
    return canvas

r=requests.get(image_url,timeout=30); r.raise_for_status()
open("product_image","wb").write(r.content)
product=Image.open("product_image").convert("RGB")
# Keep the source aspect ratio; never crop or stretch the product.
make_scene("scene1.png","intro",product)
make_scene("scene2.png","hero",product)
make_scene("scene3.png","outro",product)

for i in range(1,4):
    src=f"scene{i}.png"; dst=f"clip{i}.mp4"
    vf=("scale=1188:2112,zoompan=z='min(zoom+0.0008,1.06)':"
        "d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
        "fade=t=in:st=0:d=0.25,fade=t=out:st=3.7:d=0.25,format=yuv420p")
    subprocess.run(["ffmpeg","-y","-loop","1","-i",src,"-t","4","-vf",vf,
                    "-c:v","libx264","-preset","veryfast","-r",str(FPS),
                    "-pix_fmt","yuv420p",dst],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

with open("clips.txt","w") as f:
    for i in range(1,4): f.write(f"file 'clip{i}.mp4'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","clips.txt","-c","copy",
                "output/gadget-glow-reel.mp4"],check=True,
               stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

if voice_url:
    audio=requests.get(voice_url,timeout=30); audio.raise_for_status()
    open("voice_audio","wb").write(audio.content)
    subprocess.run(["ffmpeg","-y","-i","output/gadget-glow-reel.mp4","-i","voice_audio",
                    "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac",
                    "-shortest","output/final.mp4"],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    os.replace("output/final.mp4","output/gadget-glow-reel.mp4")
print("Created 12-second, three-scene Gadget Glow Reel.")
