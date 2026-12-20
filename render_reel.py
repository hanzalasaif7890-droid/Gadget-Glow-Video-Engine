import os, math, subprocess, requests
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W,H,FPS,SECONDS = 540,960,30,12
TITLE=os.getenv("PRODUCT_TITLE","Featured Gadget").strip()
CODE=os.getenv("PRODUCT_CODE","GG000000").strip()
OFFER=os.getenv("OFFER_TEXT","").strip()
IMAGE_URL=os.environ["IMAGE_URL"]
VOICE_URL=os.getenv("VOICE_URL","").strip()
os.makedirs("output",exist_ok=True)
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def ft(n,b=True): return ImageFont.truetype(BOLD if b else REG,n)
def ease(t): return 1-(1-max(0,min(1,t)))**3
def draw_center(d,xy,text,f,fill):
    box=d.textbbox((0,0),text,font=f); d.text((xy[0]-(box[2]-box[0])/2,xy[1]),text,font=f,fill=fill)
def bg(t):
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        q=y/(H-1); c=(int(5+7*q),int(12+20*q),int(29+39*q))
        for x in range(W): p[x,y]=c
    d=ImageDraw.Draw(im)
    # Animated orbit accents
    cx,cy=500,130
    r=100+int(10*math.sin(t*2))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(11,61,122))
    x=-90+int((t*55)%760)
    d.ellipse((x,820,x+210,1030),fill=(8,43,91))
    return im
def rounded_product(frame, product, box, scale=1.0):
    x,y,w,h=box
    w2=max(1,int(w*scale)); h2=max(1,int(h*scale))
    thumb=ImageOps.contain(product,(w2-26,h2-26),method=Image.Resampling.LANCZOS)
    card=Image.new("RGB",(w2,h2),(255,255,255))
    card.paste(thumb,((w2-thumb.width)//2,(h2-thumb.height)//2))
    mask=Image.new("L",(w2,h2),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,w2-1,h2-1),radius=25,fill=255)
    frame.paste(card,(x+(w-w2)//2,y+(h-h2)//2),mask)
def frame_at(t,product):
    scene=min(2,int(t//4)); local=t-scene*4
    im=bg(t); d=ImageDraw.Draw(im)
    # Brand pill slides in
    bx=-190+int(220*ease(local/.45))
    d.rounded_rectangle((bx,35,bx+180,82),radius=22,fill=(19,105,220))
    d.text((bx+17,47),"GADGET GLOW",font=ft(19),fill="white")
    if scene==0:
        y=150-int(45*ease(local/.55))
        d.text((32,y),"MEET YOUR",font=ft(29),fill=(119,184,255))
        for i,line in enumerate([TITLE[:25],TITLE[25:50]]):
            if line.strip(): d.text((30,y+55+i*43),line,font=ft(37),fill="white")
        d.text((32,340),"A closer look at your next gadget.",font=ft(18,False),fill=(205,220,242))
        scale=0.88+0.12*ease(local/.8)+.025*math.sin(local*3)
        rounded_product(im,product,(55,420,430,390),scale)
        d=ImageDraw.Draw(im)
        d.text((32,850),"DISCOVER MORE  →",font=ft(22),fill=(119,184,255))
    elif scene==1:
        draw_center(d,(270,155),"UP CLOSE",ft(38),(119,184,255))
        draw_center(d,(270,215),"MADE FOR EVERYDAY",ft(26),"white")
        scale=.9+.1*ease(local/.7)+.025*math.sin(local*3)
        rounded_product(im,product,(35,300,470,455),scale)
        d=ImageDraw.Draw(im)
        if OFFER:
            d.rounded_rectangle((35,795,505,865),radius=18,fill=(255,191,64))
            draw_center(d,(270,813),OFFER[:38],ft(20),(18,24,35))
        else:
            draw_center(d,(270,810),TITLE[:35],ft(22),"white")
    else:
        # End card keeps the product visible, with animated CTA entrance.
        d.text((32,155),"FIND YOUR",font=ft(30),fill=(119,184,255))
        d.text((32,200),"NEXT GADGET",font=ft(43),fill="white")
        rounded_product(im,product,(130,300,280,250),.92+.04*math.sin(local*3))
        d=ImageDraw.Draw(im)
        pop=ease(local/.55); y=610+int(55*(1-pop))
        d.rounded_rectangle((35,y,505,y+165),radius=24,fill=(18,105,225))
        d.text((62,y+27),"LINK IN BIO",font=ft(37),fill="white")
        d.text((63,y+91),"Search: "+CODE,font=ft(25),fill="white")
        draw_center(d,(270,835),"GADGET GLOW",ft(29),"white")
    # Small animated accent streaks
    d=ImageDraw.Draw(im)
    sx=int((t*145)%650)-80
    d.line((sx,105,sx+45,105),fill=(65,155,255),width=4)
    return im

resp=requests.get(IMAGE_URL,timeout=30); resp.raise_for_status()
open("product_image","wb").write(resp.content)
product=Image.open("product_image").convert("RGB")
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-movflags","+faststart",
     "output/gadget-glow-reel.mp4"]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(FPS*SECONDS):
        proc.stdin.write(frame_at(n/FPS,product).tobytes())
finally:
    proc.stdin.close()
if proc.wait()!=0: raise RuntimeError("FFmpeg video render failed")
if VOICE_URL:
    a=requests.get(VOICE_URL,timeout=30); a.raise_for_status(); open("voice_audio","wb").write(a.content)
    subprocess.run(["ffmpeg","-y","-i","output/gadget-glow-reel.mp4","-i","voice_audio",
        "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest","output/final.mp4"],check=True)
    os.replace("output/final.mp4","output/gadget-glow-reel.mp4")
print("Created 12-second animated Gadget Glow ad with moving product, kinetic text and CTA.")
