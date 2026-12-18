from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, math, subprocess, pathlib, sys, random
P=pathlib.Path(__file__).resolve().parent; D=P.parent/'dist'; D.mkdir(exist_ok=True)
FPS=30
A=[0,3,7,11,15,19,23,27,30]
imgs={k:Image.open(P/(k+'.png')).convert('RGB') for k in ('bakery','father','baker','party')}
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
SERIF='/System/Library/Fonts/Supplemental/Georgia Bold.ttf'
MINT=(188,255,141); WHITE=(249,248,231); MUTED=(183,211,189); DARK=(7,23,19)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def out(x):return 1-(1-max(0,min(1,x)))**3
def fnt(sz,bold=True,serif=False):return ImageFont.truetype(SERIF if serif else (BOLD if bold else FONT),max(1,int(sz)))
def text(dr,xy,s,sz,color=WHITE,bold=True,anchor=None,serif=False):dr.text(xy,s,font=fnt(sz,bold,serif),fill=color,anchor=anchor,stroke_width=0)
# Composited stylized icing title, anchored to the cake surface.
party=imgs['party']; pi=party.size; pd=ImageDraw.Draw(party)
pd.text((int(pi[0]*.55),int(pi[1]*.80)), 'Mila', font=fnt(int(pi[0]*.05),True,True),fill=(47,108,53),stroke_width=2,stroke_fill=(90,134,63),anchor='mm')
def roundbox(dr,box,fill,outline=None,r=24,width=2): dr.rounded_rectangle(tuple(int(x) for x in box),radius=int(r),fill=fill,outline=outline,width=width)
def gradient(w,h,kind='green'):
 yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
 r=np.clip(1-np.sqrt(((xx-w*.64)/(w*.8))**2+((yy-h*.45)/(h*.92))**2),0,1)[...,None]
 base=np.array([4,15,13] if kind=='green' else [15,22,18],dtype=np.float32)
 hi=np.array([24,81,54] if kind=='green' else [74,53,23],dtype=np.float32)
 return Image.fromarray(np.uint8(base+(hi-base)*r))
def cover(img,w,h,zoom=1,panx=0,pany=0,angle=0):
 iw,ih=img.size; z=max(w/iw,h/ih)*zoom; cx=iw*.5+panx*iw; cy=ih*.5+pany*ih
 # affine inverse transform: rotation and camera translation with enough overscan to avoid edges
 rad=math.radians(angle); ca=math.cos(rad)/z; sa=math.sin(rad)/z
 cx=max((abs(ca)*w+abs(sa)*h)/2,min(iw-(abs(ca)*w+abs(sa)*h)/2,cx));cy=max((abs(sa)*w+abs(ca)*h)/2,min(ih-(abs(sa)*w+abs(ca)*h)/2,cy))
 return img.transform((w,h),Image.Transform.AFFINE,(ca,-sa,cx-ca*w/2+sa*h/2,sa,ca,cy-sa*w/2-ca*h/2),resample=Image.Resampling.BICUBIC)
def make_shade(w,h,vertical,side=False):
 yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
 if vertical: a=np.clip((yy/h-.45)/.55,0,1)*202+np.clip((.18-yy/h)/.18,0,1)*70
 else: a=np.clip((yy/h-.62)/.38,0,1)*165+np.clip((.60-xx/w)/.6,0,1)*140
 a=np.clip(a,0,218).astype(np.uint8); ar=np.zeros((h,w,4),dtype=np.uint8);ar[:,:,:3]=[3,12,8];ar[:,:,3]=a
 return Image.fromarray(ar,'RGBA')
def overlay_card(img,xy,size,tag,main,sub='',accent=True):
 x,y=map(int,xy);w,h=map(int,size); lay=Image.new('RGBA',(w+40,h+40));d=ImageDraw.Draw(lay);roundbox(d,(8,9,w+12,h+13),(0,0,0,135),r=32)
 lay=lay.filter(ImageFilter.GaussianBlur(10));d=ImageDraw.Draw(lay)
 roundbox(d,(0,0,w,h),(245,248,226,255) if accent else (13,44,30,246),r=25,outline=(162,231,139,190),width=2)
 color=(19,55,35) if accent else WHITE
 text(d,(24,21),tag,22,(69,106,64) if accent else MINT,True)
 text(d,(24,55),main,32,color,True)
 if sub:text(d,(24,h-29),sub,19,color,False,anchor='ls')
 img.alpha_composite(lay,(x,y))
def phone(mode,progress):
 PW,PH=610,1080
 ph=Image.new('RGBA',(PW,PH));d=ImageDraw.Draw(ph)
 # rounded, beveled cast body with a specular metallic rim
 roundbox(d,(14,15,596,1070),(0,0,0,120),r=88)
 roundbox(d,(0,0,588,1062),(127,158,138),r=86,outline=(224,244,215),width=5)
 roundbox(d,(12,10,576,1050),(35,53,42),r=77,outline=(15,24,16),width=3)
 roundbox(d,(25,23,563,1036),(11,30,23),r=66,outline=(83,129,94),width=2)
 roundbox(d,(216,37,375,68),(1,8,5),r=17)
 text(d,(53,54),'11:48',25,WHITE);text(d,(525,54),'● ◇',19,WHITE,anchor='ra')
 roundbox(d,(34,91,553,195),(20,60,41),r=24)
 d.ellipse((53,111,115,173),fill=MINT);text(d,(84,139),'•••',26,(15,49,32),anchor='mm')
 text(d,(137,112),'June Bakery',32,WHITE)
 text(d,(137,150),'AI assistant · 24/7',23,MUTED,False)
 # each bubble reveals as an independent UI layer
 def bubble(y,h,lines,side,delay):
  q=out((progress-delay)/.16)
  if q<=.02:return
  w=462 if side=='ai' else 431;x=46 if side=='ai' else 108;yy=int(y+29*(1-q))
  lay=Image.new('RGBA',(PW,PH));ld=ImageDraw.Draw(lay)
  bg=(35,78,54,255) if side=='ai' else MINT+(255,)
  roundbox(ld,(x,yy,x+w,yy+h),bg,r=26)
  for j,line in enumerate(lines):text(ld,(x+21,yy+24+j*42),line,30,WHITE if side=='ai' else DARK)
  lay.putalpha(lay.getchannel('A').point(lambda p:int(p*q)));ph.alpha_composite(lay)
 if mode==2:
  bubble(240,133,['Order #1842.','The cake says Mia.'],'you',.04)
  bubble(401,130,['Her name is Mila.','Can you fix it?'],'you',.25)
  if progress>.5:
   roundbox(d,(47,569,156,625),(35,78,54),r=26)
   for j in range(3):d.ellipse((65+j*26,590,74+j*26,599),fill=(int(137+45*math.sin(progress*20-j)),208,145))
 elif mode==3:
  bubble(240,92,['Can you fix it?'],'you',.02)
  bubble(360,150,['Yes, it’s still editable.','Change Mia to Mila?'],'ai',.18)
  if progress>.60:
   roundbox(d,(61,570,524,668),(185,247,138),r=25);text(d,(292,617),'Confirm change',31,DARK,anchor='mm')
 elif mode==4:
  bubble(240,92,['Yes, Mila. Thank you!'],'you',.03)
  bubble(362,170,['Updated to Mila.','Pickup stays at 10 AM.'],'ai',.21)
  if progress>.52:
   d.ellipse((216,580,372,736),fill=MINT);d.line([(248,652),(281,692),(344,618)],fill=DARK,width=15,joint='curve')
 roundbox(d,(48,954,542,1008),(43,71,53),r=26);text(d,(73,968),'Message',24,MUTED,False);d.ellipse((493,964,532,1002),fill=MINT)
 d.line((41,205,545,205),fill=(91,129,91),width=1)
 return ph
def perspective_phone(src,size,angle,tilt):
 # project a rotating phone plane into a foreshortened quadrilateral.
 w,h=size; yaw=math.radians(angle); pitch=math.radians(tilt); sx=math.cos(yaw); sy=math.cos(pitch); margin=58; hw=w*sx/2; hh=h*sy/2
 skew=math.sin(yaw)*h*.10; rise=math.sin(pitch)*w*.14
 outw=w+2*margin;outh=h+2*margin; cx=outw/2;cy=outh/2
 quad=[(cx-hw-skew,cy-hh+rise),(cx+hw+skew,cy-hh-rise),(cx+hw-skew,cy+hh+rise),(cx-hw+skew,cy+hh-rise)]
 u=[(0,0),(src.width,0),(src.width,src.height),(0,src.height)]
 mat=[];vec=[]
 for (x,y),(a,b) in zip(quad,u):
  mat.extend([[x,y,1,0,0,0,-a*x,-a*y],[0,0,0,x,y,1,-b*x,-b*y]]);vec.extend([a,b])
 coef=np.linalg.solve(np.array(mat),np.array(vec))
 return src.transform((outw,outh),Image.Transform.PERSPECTIVE,coef,resample=Image.Resampling.BICUBIC)
def frame(idx,local,w,h,bg,shade):
 vert=h>w;S=w/1080 if vert else h/1080; t=local; dur=A[idx+1]-A[idx];p=t/dur; q=out(t/.58); phase=ease(p)
 # photograph-like animated film backgrounds with controlled camera drift and roll
 if idx in (0,1,5,6):
  src=imgs[{0:'bakery',1:'father',5:'baker',6:'party'}[idx]]
  zoom=1.12+.12*phase; xloc={0:.06,1:-.02,5:-.015,6:.01}[idx]
  img=cover(src,w,h,zoom,xloc+(.028 if idx%2==0 else -.022)*phase,.016*math.sin(p*math.pi),(-1.7+3.1*phase) if idx in (0,6) else (1.2-2.2*phase)).convert('RGBA')
  img.alpha_composite(shade)
 else:img=bg.copy().convert('RGBA')
 dr=ImageDraw.Draw(img)
 # cinematic design: restrained moving orbit arcs for motion-graphics scenes.
 if idx in (2,3,4,7):
  cx=w*.67 if not vert else w*.5;cy=h*.48 if not vert else h*.50
  for k in range(5):
   r=int((180+k*112)*S*(1+.06*phase));dr.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(26+k*5,79+k*7,49+k*4,255),width=max(1,int(2*S)))
   ang=p*1.9+k*1.24;xx=cx+math.cos(ang)*r;yy=cy+math.sin(ang)*r;dr.ellipse((xx-4*S,yy-4*S,xx+4*S,yy+4*S),fill=MINT)
 # shot ID and contextual title
 Z=lambda n:int(n*S)
 margin=Z(68); top=Z(55)
 if idx!=7:
  text(dr,(margin,top),'THE MISSING L  /  0'+str(idx+1),Z(23),MINT)
 # caption/hero lines for picture scenes
 if idx in (0,1,5,6):
  info={0:('11:47 PM','It’s almost','midnight.'),1:('ONE SMALL MISTAKE','Her birthday','is tomorrow.'),5:('06:00 AM','The first shift.','The right name.'),6:('THE BIRTHDAY','MILA.','One letter. Everything.') }[idx]
  # text sits over a gradient without covering central faces.
  y=h-Z(284) if vert else h-Z(280)
  text(dr,(margin,y+Z(20)*(1-q)),info[0],Z(24),MINT)
  if idx==6:
   text(dr,(margin,y+Z(55)),info[1],Z(104),MINT,serif=True)
   text(dr,(margin,y+Z(164)),info[2],Z(42),WHITE)
  else:
   text(dr,(margin,y+Z(55)),info[1],Z(70 if vert else 78),WHITE)
   text(dr,(margin,y+Z(135)),info[2],Z(70 if vert else 78),MINT,serif=True)
  if idx==0 and p>.34:
   ox=int(w*.53) if not vert else Z(90); oy=Z(95) if not vert else Z(195)
   overlay_card(img,(ox,int(oy+Z(40)*(1-out((p-.34)/.25)))),(Z(590) if not vert else Z(770),Z(127)),'WHATSAPP  ·  11:47 PM','Is it too late to fix a typo?',accent=True)
  if idx==5 and p>.30:
   ox=int(w*.63) if not vert else Z(110);oy=Z(100) if not vert else Z(195)
   overlay_card(img,(ox,oy),(Z(570) if not vert else Z(800),Z(144)),'BAKERY TICKET #1842','MILA','PICKUP   10:00 AM')
 elif idx in (2,3,4):
  labels={2:('ORDER #1842','One missing','letter.','MIA  →  MILA'),3:('STILL EDITABLE','Before the','first shift.','ORDER STATUS  /  EDITABLE'),4:('CONFIRMATION','One message.','All sorted.','ORDER UPDATED  /  MILA')}[idx]
  x=margin;y=Z(220) if not vert else Z(135)
  text(dr,(x,y),labels[0],Z(23),MINT)
  text(dr,(x,y+Z(55+25*(1-q))),labels[1],Z(92 if not vert else 77),WHITE)
  text(dr,(x,y+Z(155+25*(1-q)) if not vert else y+Z(139)),labels[2],Z(96 if not vert else 84),MINT,serif=True)
  if not vert:text(dr,(x,y+Z(335)),labels[3],Z(31),MUTED)
  ph=phone(idx,p)
  sw=Z(535 if not vert else 600);sh=int(sw*1.77)
  ang={2:-29,3:19,4:-17}[idx]*(1-phase)+{2:8,3:-8,4:5}[idx]*phase
  tilted=perspective_phone(ph,(sw,sh),ang,5*math.sin(p*math.pi));px=int(w*.72-tilted.width/2) if not vert else int(w/2-tilted.width/2);py=int(h*.55-tilted.height/2+Z(110)*(1-q)) if not vert else int(h*.59-tilted.height/2+Z(100)*(1-q))
  img.alpha_composite(tilted,(px,py))
  if vert:
   dr=ImageDraw.Draw(img);text(dr,(margin,h-Z(125)),labels[3],Z(31),MUTED)
  if idx==4 and p>.58 and not vert:
   overlay_card(img,(Z(770),h-Z(265)),(Z(395),Z(122)),'TICKET UPDATED','MILA')
 else:
  # original custom speech mark, animated end lockup.
  cx=w//2;cy=int(h*.35);size=Z(154 if not vert else 185);r=int(size*(.78+.22*out(t/.62)))
  dr.rounded_rectangle((cx-r,cy-r*.78,cx+r,cy+r*.67),radius=Z(48),fill=MINT)
  dr.polygon([(cx-r*.5,cy+r*.55),(cx-r*.7,cy+r*1.0),(cx+r*.1,cy+r*.55)],fill=MINT)
  for j in (-1,0,1):dr.ellipse((cx+j*r*.53-r*.105,cy-r*.105,cx+j*r*.53+r*.105,cy+r*.105),fill=DARK)
  text(dr,(cx,int(h*.57)),'Always within',Z(102 if not vert else 91),WHITE,anchor='mm',serif=True)
  text(dr,(cx,int(h*.68)),'reach.',Z(133 if not vert else 113),MINT,anchor='mm',serif=True)
  text(dr,(cx,int(h*.80)),'Customer support on WhatsApp · 24/7',Z(31 if not vert else 28),WHITE,False,anchor='mm')
 # progress bar; subtle filmic accent
 dr=ImageDraw.Draw(img); yy=h-Z(34);x1=margin;x2=w-margin;dr.line((x1,yy,x2,yy),fill=(81,109,82),width=Z(3));dr.line((x1,yy,x1+(x2-x1)*(A[idx]+t)/30,yy),fill=MINT,width=Z(3))
 # very brief light leak across cut (no distracting flashes)
 if t<.23 and idx>0:
  l=Image.new('RGBA',(w,h),(255,210,121,int(25*(1-t/.23))));img.alpha_composite(l)
 return img.convert('RGB')
def render(mode):
 w,h=(1920,1080) if mode=='landscape' else (1080,1920)
 bg=gradient(w,h);shade=make_shade(w,h,h>w)
 out=D/('film.mp4' if mode=='landscape' else 'social.mp4')
 temp=P/('visual-'+mode+'.mp4')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(8):
   for j in range((A[i+1]-A[i])*FPS):
    im=frame(i,j/FPS,w,h,bg,shade);proc.stdin.write(im.tobytes())
    if mode=='landscape' and j==int((A[i+1]-A[i])*FPS*.68):im.save(D/f'shot{i}.jpg',quality=94)
   print(mode,'shot',i+1,'done',flush=True)
 finally:
  proc.stdin.close()
  if proc.wait():raise RuntimeError('encode failed')
 music=P/'soundtrack.m4a'
 if not music.exists(): music=P/'score.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(temp),'-i',str(music),'-c:v','copy','-c:a','aac','-b:a','192k','-t','30','-movflags','+faststart',str(out)],check=True)
 print('Rendered',out,flush=True)
if __name__=='__main__':
 Image.open(P/'bakery.png').convert('RGB').save(D/'cover.jpg',quality=92)
 modes=sys.argv[1:] or ['landscape','portrait']
 if modes==['preview']:
  bg=gradient(1920,1080);shadow=make_shade(1920,1080,False)
  for i in range(8):frame(i,(A[i+1]-A[i])*.68,1920,1080,bg,shadow).save(D/f'shot{i}.jpg',quality=90)
 else:
  for mode in modes:render(mode)
