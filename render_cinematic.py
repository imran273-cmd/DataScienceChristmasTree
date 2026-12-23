"""Original cinematic data science Christmas greeting.
Real bold LaTeX glyph atlas; deterministic 2.5-D animation and original synthesized score.
Run: python render_cinematic.py --output DataScienceChristmasTree_Cinematic_Tagline.mp4
"""
from pathlib import Path
import argparse, math, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from matplotlib.font_manager import FontProperties, findfont
from formulas import ROWS, TRUNK, CROWN, TITLE, TAGLINE, TEAM

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--width',type=int,default=1080)
p.add_argument('--fps',type=int,default=30)
p.add_argument('--output',default='DataScienceChristmasTree_Cinematic_Tagline.mp4')
p.add_argument('--stills',action='store_true')
args=p.parse_args()
W=args.width; H=W*16//9; S=W/720
assert W%18==0
DURATION=17
rng=np.random.default_rng(20261225)
RES=Image.Resampling.LANCZOS
G=(2,255,80); CORE=(110,255,136); GOLD=(255,194,52)
def clamp(v): return min(1,max(0,float(v)))
def smooth(v): v=clamp(v); return v*v*(3-2*v)
def cubic(v): return 1-(1-clamp(v))**3
def xy(x,y): return (round(x*S),round(y*S))
def ellipse(d,x,y,r,color): d.ellipse((*xy(x-r,y-r),*xy(x+r,y+r)),fill=color)
def line(d,pts,color,w): d.line([xy(x,y) for x,y in pts],fill=color,width=max(1,round(w*S)),joint='curve')
def rgb(c,a): return tuple(int(v*clamp(a)) for v in c)
def load_font(family,size,bold=False):
 return ImageFont.truetype(findfont(FontProperties(family=family,weight='bold' if bold else 'normal')),max(1,round(size*S)))

# The crimson scene has a light shaft, atmospheric haze, and soft vignette.
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=x/W; y=y/H
center=np.exp(-((x-.50)**2/.105+(y-.50)**2/.29))
halo=np.exp(-((x-.50)**2/.03+(y-.30)**2/.10))
ground=np.exp(-((x-.50)**2/.10+(y-.80)**2/.012))
texture=np.sin(x*18+y*5)*np.sin(y*19-x*6)*3
noise=rng.normal(0,1.5,(H,W))
bg=np.stack([17+90*center+19*halo+20*ground+texture+noise,
  1+7*center+3*halo+6*ground+noise*.35,
  6+11*center+5*halo+4*ground+noise*.45],axis=-1)
base=Image.fromarray(np.uint8(np.clip(bg,0,255)),'RGB')
del bg,x,y,center,halo,ground,texture,noise

def sprite(mask,color,glowcolor,outline=True):
 # Bold LaTeX + thin subpixel contour; colored corona is separate from the sharp core.
 pad=round(16*S)
 m=Image.new('L',(mask.width+pad*2,mask.height+pad*2)); m.paste(mask,(pad,pad))
 if outline:
  k=2*max(1,round(.72*S))+1
  m=Image.blend(m,m.filter(ImageFilter.MaxFilter(k)),.43)
 halo=m.filter(ImageFilter.GaussianBlur(8*S)).point(lambda a:min(255,round(a*.57)))
 near=m.filter(ImageFilter.GaussianBlur(2.4*S)).point(lambda a:min(255,round(a*.85)))
 im=Image.new('RGBA',m.size); layer=Image.new('RGBA',m.size,glowcolor); layer.putalpha(halo); im.alpha_composite(layer)
 layer.putalpha(near); im.alpha_composite(layer)
 layer=Image.new('RGBA',m.size,color); layer.putalpha(m); im.alpha_composite(layer)
 return im

atlas=[Image.open(ROOT/'latex'/f'{i:02d}.png').convert('L') for i in range(sum(len(row) for _,row in ROWS)+len(TRUNK)+1)]
def formula_row(indices,width,max_h):
 sizes=[atlas[i].size for i in indices]; gap=17*S
 scale=min((width*S-gap*(len(indices)-1))/sum(a for a,b in sizes),max_h*S/max(b for a,b in sizes))
 masks=[atlas[i].resize((max(1,round(a*scale)),max(1,round(b*scale))),RES) for i,(a,b) in zip(indices,sizes)]
 total=sum(m.width for m in masks)+gap*(len(masks)-1)
 offset=-total/2
 out=[]
 for m in masks:
  out.append((sprite(m,CORE,G),(offset+m.width/2)/S))
  offset+=m.width+gap
 return out
pieces=[]; i=0
for k,(width,expr) in enumerate(ROWS):
 n=len(expr); row=formula_row(list(range(i,i+n)),max(width*81,250 if n==2 else 140),49)
 for sp,dx in row:
  pieces.append((sp,360+dx,929-k*67,1.9+k*.68+rng.uniform(0,.23),rng.uniform(0,6.28),rng.uniform(-1,1)))
 i+=n
# Trunk and crown use the same real LaTeX atlas.
for k in range(len(TRUNK)):
 for sp,dx in formula_row([i+k],220 if k==0 else 145,31 if k==0 else 28):
  pieces.append((sp,360,992+k*31,2.0+k*.12,4+k,.4))
i+=len(TRUNK)
crown=formula_row([i],258,52)[0][0]

def text_sprite(s,size,family='DejaVu Serif',max_width=650):
 font=load_font(family,size,True)
 while font.getlength(s)>max_width*S: font=ImageFont.truetype(font.path,font.size-1)
 box=font.getbbox(s,stroke_width=0); m=Image.new('L',(box[2]-box[0]+4,box[3]-box[1]+4))
 ImageDraw.Draw(m).text((2-box[0],2-box[1]),s,font=font,fill=255)
 return sprite(m,(255,238,175),(255,166,18),False)
title=text_sprite(TITLE,37)
def tagline_sprite(s):
 font=ImageFont.truetype(findfont(FontProperties(family='DejaVu Serif',style='italic',weight='normal')),round(19*S))
 while font.getlength(s)>645*S:
  font=ImageFont.truetype(font.path,font.size-1)
 b=font.getbbox(s); mask=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4))
 ImageDraw.Draw(mask).text((2-b[0],2-b[1]),s,font=font,fill=255)
 return sprite(mask,(255,235,191),(224,153,49),False)
tagline=tagline_sprite(TAGLINE)
team=text_sprite(TEAM,29,'DejaVu Sans')

def paste(im,sp,x,y,alpha=1,scale=1,angle=0):
 if alpha<=.002: return
 if abs(scale-1)>.006:
  sp=sp.resize((max(2,round(sp.width*scale)),max(2,round(sp.height*scale))),RES)
 if abs(angle)>.1: sp=sp.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 a=sp.getchannel('A')
 if alpha<.998: a=a.point(lambda v:round(v*alpha))
 cx,cy=xy(x,y); im.paste(sp,(cx-sp.width//2,cy-sp.height//2),a)

# Three depth layers: bokeh, floating snow, orbiting emerald and gold dust.
snows=[(rng.uniform(-30,750),rng.uniform(0,1320),rng.uniform(12,65),rng.uniform(.6,4.2),rng.uniform(.15,.8),rng.uniform(0,6.28)) for _ in range(125)]
bokeh=[(rng.uniform(0,720),rng.uniform(0,1280),rng.uniform(5,23),rng.uniform(5,20),rng.uniform(.1,.5)) for _ in range(27)]
particles=[(rng.uniform(0,1),rng.uniform(0,6.28),rng.uniform(.8,1.18),rng.uniform(.5,2.5),rng.uniform(0,1),rng.uniform(.55,1.45)) for _ in range(530)]
burst=[(rng.uniform(0,6.28),rng.uniform(45,260),rng.uniform(.9,3.4),rng.uniform(.7,1.45)) for _ in range(180)]
spark_path=[(rng.uniform(0,1),rng.normal(0,10),rng.normal(0,8),rng.uniform(.55,2.1),rng.uniform(0,6.28)) for _ in range(470)]
# Seeded, purely decorative data streams and charts: no real dataset is implied.
data_rng=np.random.default_rng(61223)
bitstreams=[(float(x),data_rng.uniform(-90,1280),data_rng.uniform(18,48),data_rng.integers(0,2,11),data_rng.uniform(.20,.42)) for x in (22,48,76,644,672,698)]
bit_font=load_font('DejaVu Sans Mono',12)
scatter=[(float(x),float(y)) for x,y in zip(np.linspace(0,1,13),np.clip(np.linspace(.18,.85,13)+data_rng.normal(0,.16,13),.08,.94))]
def data_motifs(d,t):
 # Graphs sit outside the tapering tree: analytics, machine learning, data engineering.
 def chart_axes(x,y,w,h,a):
  col=rgb((82,204,122),a*.55)
  line(d,[(x,y-h),(x,y),(x+w,y)],col,1)
  for v in (.33,.66):
   line(d,[(x,y-h*v),(x+w,y-h*v)],rgb((65,112,78),a*.45),.8)
 def plot_series(x,y,w,h,prog,a):
  chart_axes(x,y,w,h,a)
  values=(.12,.25,.20,.48,.41,.67,.61,.90)
  pts=[(x+j*w/(len(values)-1),y-h*v) for j,v in enumerate(values)]
  p=prog*(len(pts)-1); k=min(len(pts)-2,int(p))
  q=p-k
  part=pts[:k+1]+[(pts[k][0]+q*(pts[k+1][0]-pts[k][0]),pts[k][1]+q*(pts[k+1][1]-pts[k][1]))]
  line(d,part,rgb((106,255,157),a),2)
  for px,py in part: ellipse(d,px,py,2,rgb((255,208,79),a))
 def histogram(x,y,w,h,prog,a):
  chart_axes(x,y,w,h,a)
  vals=(.20,.43,.74,.98,.72,.43,.20)
  step=w/len(vals)
  for j,v in enumerate(vals):
   growth=cubic((prog-j*.035)/.7)
   if growth<=0:continue
   x1=x+j*step+2; x2=x+(j+1)*step-2; y1=y-h*v*growth
   d.rectangle((*xy(x1,y1),*xy(x2,y)),fill=rgb((60,235,123),a*.61))
   line(d,[(x1,y1),(x2,y1)],rgb((255,210,87),a),1)
 def network(x,y,w,h,prog,a):
  nodes=[[(x,y+h*.24),(x,y+h*.76)],
   [(x+w*.48,y),(x+w*.48,y+h*.5),(x+w*.48,y+h)],
   [(x+w,y+h*.28),(x+w,y+h*.72)]]
  for k in range(2):
   for ax,ay in nodes[k]:
    for bx,by in nodes[k+1]:
     f=clamp(prog*2-k)
     if f<=0:continue
     line(d,[(ax,ay),(ax+(bx-ax)*f,ay+(by-ay)*f)],rgb((70,190,116),a*.48),.9)
     if f>=.99:
      q=(t*.7+ay*.017+by*.009)%1
      ellipse(d,ax+(bx-ax)*q,ay+(by-ay)*q,1.8,rgb((255,212,88),a))
  for j,layer in enumerate(nodes):
   for px,py in layer:
    if prog*3>=j:
     r=4.3; d.ellipse((*xy(px-r,py-r),*xy(px+r,py+r)),outline=rgb((118,255,166),a),width=max(1,int(S)))
     ellipse(d,px,py,1.9,rgb((255,218,100),a))
 def scatterplot(x,y,w,h,prog,a):
  chart_axes(x,y,w,h,a)
  for j,(px,py) in enumerate(scatter):
   if prog>=j/len(scatter):ellipse(d,x+px*w,y-py*h,2.4,rgb((135,255,178),a))
  u=cubic((prog-.5)/.5)
  if u>0:line(d,[(x,y-h*.17),(x+w*u,y-h*(.17+.68*u))],rgb((255,208,79),a),1.5)
 for delay,draw,x,y,w,h in [
  (2.5,histogram,77,430,100,68),
  (4.1,plot_series,548,422,100,65),
  (5.3,scatterplot,45,600,92,66),
  (6.8,network,585,535,88,75)]:
  a=smooth((t-delay)/.7)*(.72+.07*math.sin(t*1.4+delay))
  if a>0:draw(x,y,w,h,cubic((t-delay)/2.0),a)
 # Low-opacity binary drift at the very edges, not over formulas.
 for j,(x,y,v,bits,opacity) in enumerate(bitstreams):
  for k,bit in enumerate(bits):
   yy=(y+k*18+t*v)%1380-50
   if 125<yy<1080:
    a=opacity*(.45+.55*math.sin(.55*k+t*1.7+j)**2)
    d.text(xy(x,yy),str(int(bit)),font=bit_font,fill=rgb((56,166,96),a),anchor='mm')
def helix(u):
 # Six luminous front folds sit in the gaps between equations, connected
 # by dim rising rear passages rather than obscuring the LaTeX.
 k=min(10,int(u*11)); v=min(1,u*11-k); tier=k//2
 r=334-60*tier; Y=963-134*tier
 if k%2==0:
  return 360-r*math.cos(math.pi*v),Y+3*math.sin(math.pi*v),.45+.55*math.sin(math.pi*v)
 rnext=r-60
 return 360+((1-v)*r+v*rnext)*math.cos(math.pi*v),Y-134*v,-.8
helix_pts=[helix(k/640) for k in range(641)]
def star(im,draw,t,a):
 if a<=0:return
 cx,cy=360,196
 a=smooth(a); r=49*(.7+.3*a)
 vs=[(cx+(r if j%2==0 else r*.42)*math.cos(-math.pi/2+j*math.pi/5),
      cy+(r if j%2==0 else r*.42)*math.sin(-math.pi/2+j*math.pi/5)) for j in range(10)]
 # faceted gold star
 for j in range(10):
  shade=[(255,245,191),(235,158,29),(255,215,91),(255,247,191),(220,131,15)][j%5]
  draw.polygon([xy(cx,cy),xy(*vs[j]),xy(*vs[(j+1)%10])],fill=rgb(shade,a))
 line(draw,vs+[vs[0]],rgb((255,244,161),a),1.7)
 # Thin cross flares, strength falling off from the center.
 pulse=.65+.35*math.sin(t*2)**2
 for ang in [0,math.pi/2,math.pi/4,-math.pi/4]:
  length=(92 if ang in (0,math.pi/2) else 56)*pulse*a
  # Draw only short gold rays outside star, not over its facets.
  for sign in (-1,1):
   if length>53 and ang!=math.pi/2:
    line(draw,[(cx+sign*53*math.cos(ang),cy+sign*53*math.sin(ang)),(cx+sign*length*math.cos(ang),cy+sign*length*math.sin(ang))],(240,176,65),1)
def frame(t):
 im=base.copy(); glow=Image.new('RGB',(W//4,H//4)); gd=ImageDraw.Draw(glow)
 def gl(x,y,r,col,a=1):
  f=S/4; X=x*f;Y=y*f;R=max(1,r*f)
  gd.ellipse((X-R,Y-R,X+R,Y+R),fill=rgb(col,a))
 deco=Image.new('RGB',(W,H)); d=ImageDraw.Draw(deco)
 data_motifs(d,t)
 for x,y,r,v,a in bokeh:
  Y=(y+t*v)%1320-20
  gl(x+7*math.sin(t*.33+y),Y,r,(255,172,142),a*.42)
 # ground glow and expanding magic rings
 formed=smooth((t-.35)/2.2); end=smooth((t-2.3)/6.8)
 for r in range(59,5,-5):
  gl(360,958,r,(25,238,90),formed*.18*math.exp(-r*r/(2*22*22)))
 for ring in range(3):
  a=formed*(.30+.15*math.sin(t*1.6+ring))
  rx=(308+ring*18)*(.5+.5*formed)
  pts=[(360+rx*math.cos(j*math.tau/160),960+(15+ring*7)*math.sin(j*math.tau/160)) for j in range(161)]
  line(d,pts,rgb((134,156,61),a),1.0)
 # Curving tornado of light, depth-sorted through perspective.
 active=smooth(t/.65)
 for u,phase,rad,sz,q,speed in particles:
  if q>.84+.16*end: continue
  th=phase+t*speed*(1.1-.55*end)+u*10
  radius=(315*(1-u)+18)*rad
  travel=clamp((t-.4)/8)
  Y=966-640*u*min(1,.18+travel*1.12)+14*math.sin(th)*(1-u)
  X=360+radius*math.cos(th)
  op=active*(.3+.7*(.5+.5*math.sin(th)))*(.5+.5*math.sin(phase+t*3)**2)
  # A sparse green corona remains after assembly; density decreases so equations read clearly.
  op*=1-.62*smooth((t-9)/2)
  c=(255,188,43) if q<.56 else (44,255,102)
  if sz>1.6: gl(X,Y,5+sz,c,op*.7)
  if q>.56 and q<.69:
   r=sz*.85; d.rectangle((*xy(X-r,Y-r),*xy(X+r,Y+r)),fill=rgb(c,op))
  else:ellipse(d,X,Y,sz*(.55+.45*(1+math.sin(th))/2),rgb(c,op))
 # Golden spiral: rear passages are dim, the front has a bright satin core.
 n=round(end*640)
 if n>0:
  for j in range(0,n-1,2):
   x1,y1,z1=helix_pts[j]; x2,y2,z2=helix_pts[min(j+2,n)]
   front=smooth((z1+.25)/.9)
   a=.09+.78*front
   # soft glow with two then sharp metallic contour
   gl(x1,y1,4+front*4,(255,165,14),a*.47)
   line(d,[(x1,y1),(x2,y2)],rgb((186,102,12),a),5+3*front)
   line(d,[(x1,y1-1.5),(x2,y2-1.5)],rgb((255,208,67),a),3.4+1.6*front)
   line(d,[(x1,y1-2.6),(x2,y2-2.6)],rgb((255,250,191),a),1.1+front*.6)
  for u,dx,dy,r,phase in spark_path:
   if u>end:continue
   X,Y,z=helix(u); a=(.25+.75*math.sin(phase+t*3.8)**2)*(.25+.75*smooth((z+.5)/1.5))
   if u<end-.12:a*=.65
   X+=dx*math.sin(phase+t*.7);Y+=dy
   ellipse(d,X,Y,r,rgb((255,212,81),a))
   if r>1.6:gl(X,Y,6,(255,188,32),a*.7)
  if end<.999:
   X,Y,z=helix(end);gl(X,Y,24,(255,190,21),1);gl(X,Y,9,(255,245,166),1)
   ellipse(d,X,Y,4.5,(255,255,210))
 # Star ignites in a shower of light.
 a=clamp((t-9.2)/.65)
 if a>0:
  for r in range(84,5,-4):
   power=math.exp(-r*r/(2*31*31))
   gl(360,196,r,(255,172,44),.88*power*smooth(a))
  b=t-9.2
  for ang,speed,r,life in burst:
   if b<life*2:
    L=speed*(1-math.exp(-b*1.5))
    X=360+math.cos(ang)*L;Y=196+math.sin(ang)*L+19*b*b
    op=(1-clamp(b/(life*2)))**1.7
    ellipse(d,X,Y,r*max(.35,op),rgb((255,211,74),op))
    if r>2:gl(X,Y,r*3,(255,179,18),op*.7)
 for x,y,speed,r,a0,ph in snows:
  X=(x+13*math.sin(t*.50+ph))%760-20; Y=(y+speed*t)%1320-20
  a0*=.67+.33*math.sin(ph+t*.7)**2
  c=rgb((255,229,219),a0*.65)
  if r>2.6: gl(X,Y,r*2,(255,237,223),a0*.3)
  if r>2.75:
   for j in range(3):
    ang=ph+t*.16+j*math.pi/3
    line(d,[(X-r*math.cos(ang),Y-r*math.sin(ang)),(X+r*math.cos(ang),Y+r*math.sin(ang))],c,.8)
  else: ellipse(d,X,Y,r*.75,c)
 glow=glow.filter(ImageFilter.GaussianBlur(3*S/4)).resize((W,H),Image.Resampling.BILINEAR)
 im=ImageChops.add(ImageChops.add(im,glow),deco)
 # Entire formula sprites fly in; no symbol-level morphing or hallucination.
 for sp,X,Y,start,phase,direction in pieces:
  u=clamp((t-start)/1.48)
  if u<=0:continue
  q=cubic(u)
  if u<1:
   radius=(1-q)*208
   th=phase+u*5.8
   x=X+radius*math.cos(th)+direction*(1-q)*45
   y=Y+(1-q)*225+radius*.28*math.sin(th)
   sc=.55+.45*q+.23*math.sin(math.pi*u)
   angle=18*(1-q)*math.sin(th)
   alpha=smooth(u*1.9)
  else:x,y,sc,angle,alpha=X,Y,1,0,1
  paste(im,sp,x,y,alpha,sc,angle)
 paste(im,crown,360,264,smooth((t-8.55)/.8),.75+.25*cubic((t-8.55)/.8))
 star(im,ImageDraw.Draw(im),t,a)
 # Last scene: greeting fades on top and signature holds below the tree.
 title_a=smooth((t-11.2)/.9);team_a=smooth((t-11.85)/.9)
 paste(im,title,360,73+10*(1-title_a),title_a)
 tagline_a=smooth((t-11.45)/.85)
 paste(im,tagline,360,117+6*(1-tagline_a),tagline_a)
 paste(im,team,360,1137+10*(1-team_a),team_a)
 if team_a>0:
  d=ImageDraw.Draw(im)
  for sign in (-1,1):
   line(d,[(360+sign*133,1137),(360+sign*218,1137)],rgb((255,189,53),team_a*.85),1.4)
   ellipse(d,360+sign*223,1137,2.6,rgb((255,222,106),team_a))
 return im

def sound(path):
 # Original synthesized sound design: ambient harmonic pads, shimmer and star chime.
 sr=48000;n=int(DURATION*sr);t=np.arange(n)/sr; a=np.zeros(n); b=np.zeros(n)
 def add_note(freq,start,dur,amp,pan,kind):
  i=int(start*sr); N=min(int(dur*sr),n-i)
  if N<=0:return
  x=np.arange(N)/sr
  if kind=='bell':
   env=(1-np.exp(-x*65))*np.exp(-x*2.1)*np.clip((dur-x)*6,0,1)
   tone=(np.sin(2*np.pi*freq*x)+.36*np.sin(2*np.pi*freq*2.01*x)+.15*np.sin(2*np.pi*freq*3.97*x))*env
  else:
   env=np.minimum(1,x/.8)*np.minimum(1,(dur-x)/1.3)
   tone=(.7*np.sin(2*np.pi*freq*x+.15*np.sin(2*np.pi*.2*x))+.16*np.sin(2*np.pi*freq*2*x)+.10*np.sin(2*np.pi*freq*1.004*x))*env
  a[i:i+N]+=amp*tone*math.sqrt((1-pan)/2);b[i:i+N]+=amp*tone*math.sqrt((1+pan)/2)
 for start,notes in [(0,[48,55,60,64,67]),(4,[45,52,57,60,64]),(8,[41,48,53,57,60]),(11,[48,55,60,64,67,72])]:
  for k,m in enumerate(notes):add_note(440*2**((m-69)/12),start,6,.045,(-1)**k*.48,'pad')
 for k,time in enumerate([1.8,2.65,3.5,4.35,5.35,6.15,7.0,8.0,8.8,9.25,9.37,9.49,11.2,12.0]):
  m=[72,76,79,81,79,76,79,84,88,84,88,91,79,84][k]
  add_note(440*2**((m-69)/12),time,2.5,.04 if k<9 else .10,math.sin(k*1.4)*.6,'bell')
 # soft colored noise for the spiral crescendo.
 rr=np.random.default_rng(721); noise=rr.normal(0,1,n)
 from scipy.signal import butter,sosfilt
 airy=sosfilt(butter(2,[300,2400],btype='bandpass',fs=sr,output='sos'),noise)
 env=np.exp(-((t-8.9)/2.45)**2)*.023
 a+=airy*env;b+=np.roll(airy,100)*env
 fade=np.minimum(1,t/.3)*np.minimum(1,(DURATION-t)/.95)
 stereo=np.clip(np.stack([a,b],axis=1)*fade[:,None]*1.7,-.96,.96)
 with wave.open(str(path),'wb') as f:f.setparams((2,2,sr,0,'NONE','not compressed'));f.writeframes((stereo*32767).astype('<i2').tobytes())

def main():
 if args.stills:
  for t in (2.5,5.5,9.6,13.5,16.0):frame(t).save(ROOT/f'check_{t}.jpg',quality=94)
  return
 with tempfile.TemporaryDirectory() as tmp:
  audio=Path(tmp)/'score.wav';sound(audio)
  command=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(args.fps),'-i','-','-i',str(audio),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',args.output]
  proc=subprocess.Popen(command,stdin=subprocess.PIPE)
  for k in range(DURATION*args.fps):
   proc.stdin.write(frame(k/args.fps).tobytes())
   if k%args.fps==0:print(f'Render {k/args.fps:.0f}/{DURATION}s',flush=True)
  proc.stdin.close()
  if proc.wait()!=0:raise RuntimeError('FFmpeg failed')
if __name__=='__main__':main()
