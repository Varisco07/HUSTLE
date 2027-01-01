"""Rifa' lo slogan sotto il logo in un'altra lingua: logo.py en "START FROM ZERO. BECOME THE HOUSE." """
import sys,hashlib,os
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/Resources/');l,s=sys.argv[1:3]
i=Image.open(R+'City/Icons/logo.png').convert('RGBA');red=i.getpixel((24,310));d=ImageDraw.Draw(i);d.rectangle((24,290,535,329),fill=red);z=44
while True:
    f=ImageFont.truetype(R+'Locandina.ttf',z);b=d.textbbox((0,0),s,font=f)
    if b[2]-b[0]<=492:break
    z-=1
d.text((280-(b[0]+b[2])/2,310-(b[1]+b[3])/2),s,font=f,fill=(246,236,214,255));i.save(R+f'City/Icons/logo_{l}.png')
