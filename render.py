#!/usr/bin/env python3
"""Free offline review renderer: espeak + Pillow + FFmpeg."""
from pathlib import Path
import subprocess as sp, wave, json, math, hashlib, re, sys
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent; O=R/'output'; O.mkdir(exist_ok=True); T=O/'work'; T.mkdir(exist_ok=True)
SR=22050; W,H=1280,720
FONT='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'; BOLD='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
C='#68e5ed'; V='#ae9cf8'; A='#ffc478'; P='#eaf4ff'; M='#a2b9cf'; D='#2a465d'
fonts={}
def font(s,b=False):
 if (s,b) not in fonts: fonts[s,b]=ImageFont.truetype(BOLD if b else FONT,s)
 return fonts[s,b]
def run(a):sp.run(list(map(str,a)),check=True)
def parts(s):
 buf=[]
 for w in s.split():
  if len(' '.join(buf+[w]))>105 and buf:yield ' '.join(buf);buf=[]
  buf.append(w)
  if len(' '.join(buf))>60 and re.search(r'[,;.!?]$',w):yield ' '.join(buf);buf=[]
 if buf:yield ' '.join(buf)
def stamp(s):
 h,r=divmod(round(s*1000),3600000);m,r=divmod(r,60000);sec,ms=divmod(r,1000);return f'{h:02}:{m:02}:{sec:02},{ms:03}'
def prepare():
 cues=[]; ci=-1; n=0
 with wave.open(str(O/'SpikingBrain.wav'),'wb') as dest:
  dest.setparams((1,2,SR,0,'NONE','not compressed'))
  for ln in (R/'narration.txt').read_text().splitlines():
   if ln.startswith('# '):ci+=1;title=ln[2:];pi=-1;continue
   if not ln.strip():continue
   pi+=1
   for q in parts(ln):
    wav=T/'phrase.wav';run(['espeak','-v','vi','-s','180','-w',wav,q])
    with wave.open(str(wav)) as w:
     assert w.getframerate()==SR and w.getnchannels()==1 and w.getsampwidth()==2
     raw=w.readframes(w.getnframes())
    start=n/SR;dest.writeframesraw(raw);n+=len(raw)//2;cues.append(dict(chapter=ci,title=title,p=pi,text=q,start=start,end=n/SR))
 (O/'SpikingBrain.srt').write_text(''.join(f'{i}\n{stamp(q["start"])} --> {stamp(q["end"])}\n{q["text"]}\n\n' for i,q in enumerate(cues,1)))
 (O/'cue_sheet.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2));return cues

def graphic(q,phase):
 im=Image.new('RGB',(W,H),'#0a1729');d=ImageDraw.Draw(im)
 def text(x,y,s,size=28,color=P,b=False,anchor='mm'):d.text((x,y),str(s),font=font(size,b),fill=color,anchor=anchor)
 def line(a,b,color=D,width=3):d.line((a,b),fill=color,width=width)
 def box(x,y,w,h,label='',color=C):
  d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill='#122c40',outline=color,width=2)
  if label:text(x+w/2,y+h/2,label,25,color,True)
 def arrow(a,b,color=C):
  line(a,b,color,4);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-14*math.cos(ang-.5),b[1]-14*math.sin(ang-.5)),(b[0]-14*math.cos(ang+.5),b[1]-14*math.sin(ang+.5))],fill=color)
 def matrix(x,y,n,s,limit,causal=False):
  for i in range(n):
   for j in range(n):d.rounded_rectangle((x+j*s,y+i*s,x+(j+1)*s-4,y+(i+1)*s-4),radius=3,fill='#31798a' if i*n+j<limit and (not causal or j<=i) else '#1c3448')
 def bars(rows,maxv,unit):
  for i,(label,v,display) in enumerate(rows):
   y=220+i*75;text(95,y+18,label,24,P,True,'lm');box(245,y,760,36,'',D);d.rounded_rectangle((245,y,245+max(2,760*v/maxv),y+36),radius=5,fill=A if '*' in display else C);text(1030,y+18,display,25,P,True,'lm')
  text(640,555,unit,20,A)
 c,p=q['chapter'],q['p']
 for x in range(60,W,80):line((x,160),(x,575),'#13263a',1)
 for y in range(160,576,65):line((45,y),(1235,y),'#13263a',1)
 text(60,40,'SPIKINGBRAIN / TECHNICAL EXPLAINER',18,C,True,'la');text(1220,40,'OFFLINE REVIEW',15,M,False,'ra');text(60,82,q['title'],40,P,True,'la');line((60,145),(1220,145),D,2)
 if c in (0,9):
  for i in range(12):
   x=130+i*92;y=345+100*math.sin(i*1.7);x2=x+92;y2=345+100*math.sin((i+1)*1.7)
   if i<11:line((x,y),(x2,y2),D,4)
   d.ellipse((x-12,y-12,x+12,y+12),fill=C if (i+phase)%3==0 else V)
  box(280,260,720,140,'SPIKINGBRAIN');text(640,435,'Beyond the Transformer',40,P,True);text(640,515,'arXiv:2509.05276 • arXiv:2604.22575',22,M)
 elif c==1:
  for i,(a,b) in enumerate([('SNN','Mã hóa xung'),('Linear Attention','Trạng thái tích lũy'),('Sparse Computing','Tính toán thưa')]):
   x=85+i*390;box(x,235,330,135,a,[C,V,A][i]);text(x+165,410,b,23,M);arrow((x+165,430),(640,500),[C,V,A][i])
  text(640,540,'SpikingBrain · kiến trúc lai',30,P,True)
 elif c==2:
  if p<6:
   for i,a in enumerate(['Query','Key','Value']):box(135+i*365,235,280,110,a,[C,V,A][i]);arrow((275+i*365,345),(640,420),[C,V,A][i])
   text(640,478,'Attention = softmax(QKᵀ / √dₖ) V',35,P,True)
  elif p<14:
   n=7 if p<9 else 12;matrix(170,215,n,27,n*n if phase else n*n//2,p>=12);text(850,295,'1M → 100M',57,A,True);text(850,365,'Context 1K → 10K',27,M);text(850,455,'O(n²)',60,C,True)
  else:
   text(640,215,'KV Cache',36,P,True)
   for i in range(8+phase*6):box(120+i%8*132,270+i//8*88,112,65,'K | V')
   text(640,535,'Context dài → cache thường tăng',25,M)
 elif c==3:
  if p<=11:
   val=[0,0,0,0,0,20,50,50,110,10,10,10][p];box(120,210,180,330,'',C);d.rectangle((140,520-val/120*280,280,520),fill=A if val>=100 else C);yy=520-100/120*280;line((100,yy),(320,yy),A,4);text(330,yy,'Ngưỡng 100',24,A,True,'lm')
   for i,a in enumerate(['+20','+30','+60']):box(500+i*175,230,150,70,a,C if p>=[5,6,8][i] else D)
   text(810,380,val,75,C if val<100 else A,True);text(810,470,'Spike = 1; reset còn 10' if p==9 else 'Spike = 1' if val>=100 else 'Spike = 0',30,P,True);text(640,555,'Integrate & Fire · ví dụ giản lược',21,M)
  else:
   matrix(100,210,10,29,100);matrix(830,210,10,29,31);arrow((410,350),(780,350));text(245,540,'Dense',28,M,True);text(975,540,'Sparse',28,C,True);text(640,282,'69,15%',55,C,True);text(640,440,'Không phải xóa trọng số',23,A)
 elif c==4:
  if p<4:matrix(160,205,12,28,144 if phase else 72,True);text(850,315,'O(n²)',65,A,True);text(850,400,'Full attention',30,M)
  elif p<14:
   for i,a in enumerate(['kₜ','vₜ','qₜ']):box(100+i*160,205,135,65,a,[C,V,A][i]);arrow((167+i*160,270),(640,335),[C,V,A][i])
   box(450,335,370,90,'State Sₜ');arrow((820,380),(900,380));box(900,335,280,90,'Output yₜ');text(640,490,'Sₜ = Sₜ₋₁ + φ(kₜ) vₜᵀ',34,P,True);text(640,545,'zₜ = zₜ₋₁ + φ(kₜ)   •   O(n) nếu trạng thái cố định',22,M)
  else:
   for i in range(12):box(100+i%6*65,230+i//6*65,55,55,'',A if i==4 else D)
   arrow((505,285),(600,335));box(600,285,260,105,'State hữu hạn');arrow((860,335),(960,335));box(960,285,220,105,'Query ?',A);text(640,515,'Nén trạng thái có thể làm mất chi tiết ở xa',29,A,True)
 elif c==5:
  if p<6:
   for i,(label,bw) in enumerate([('Full attention',550),('SpikingBrain',160)]):
    y=240+i*150;text(100,y-35,label,26,P,True,'la');box(100,y,bw,60,'Prefill',M)
    for j in range(5):box(110+bw+j*65,y,58,60,f'T{j+1}')
   text(640,555,'TTFT ≠ tốc độ sinh token · timeline minh họa',22,A)
  elif p<11:bars([('256K',7.3,'7,3×'),('512K',13.9,'13,9×'),('1M',26.5,'26,5×'),('4M',100,'>100×*')],100,'* 4M: ngoại suy baseline Qwen; không đo trực tiếp. GPU tăng theo context.')
  elif p<15:
   text(320,290,'97,7%',70,C,True);text(320,375,'Ước tính giảm năng lượng MAC',23,M);text(950,290,'150B',70,V,True);text(950,375,'Token huấn luyện tiếp · MetaX',23,M);text(640,535,'Không phải điện năng toàn hệ thống · benchmark inference dùng H100',22,A)
  else:
   for i,a in enumerate(['Tốc độ','Chất lượng','Bộ nhớ','Chi phí']):box(85+i*300,280,260,105,a)
 elif c==6:
  if p<3:text(640,290,'SpikingBrain 2.0 · 5B',62,C,True);text(640,380,'2026 • Text + Vision Language Model',30,M)
  elif p<9:matrix(140,225,8,35,64);text(280,535,'MoBA · chọn block',26,C,True);arrow((440,345),(715,345));box(715,245,400,180,'Sparse State · SSE',V);text(915,470,'SSE / SWA',26,V,True);text(640,560,'DSSA: sparse softmax + sparse linear attention',22,M)
  elif p<12:box(410,190,460,90,'Dual-Path Activation Coding');arrow((540,280),(330,380));arrow((740,280),(950,380),V);box(100,380,460,110,'FP8 · GPU');box(720,380,460,110,'INT8-Spiking',V)
  else:text(640,310,'Hiệu quả ↔ Chất lượng',55,C,True);text(640,400,'Cần benchmark kiến thức, lập trình và truy xuất',25,M)
 elif c==7:
  if p<7:bars([('FP16',10,'10 GB'),('8-bit',5,'5 GB'),('4-bit',2.5,'2,5 GB')],10,'Chỉ trọng số lý thuyết · cần runtime và định dạng hỗ trợ')
  else:
   for i,a in enumerate(['Python / JS / Flutter','OpenAI-compatible API','vLLM / Transformers','SpikingBrain']):
    box(390,185+i*92,500,70,a,C if i<3 else V)
    if i<3:arrow((640,255+i*92),(640,277+i*92))
   text(640,568,'Apple Silicon / Ollama / MLX: chưa xác minh',22,A)
 elif c==8:
  if p<5:
   for i,a in enumerate(['PO','BA','PM','Research','Design','Tech Lead','Dev','QA','QC','Security','DevOps','Marketing']):
    x=105+i%6*180;y=210+i//6*150;box(x,y,160,105,a);d.ellipse((x+51,y+79,x+67,y+95),fill=C);d.ellipse((x+93,y+79,x+109,y+95),fill=V)
   text(640,550,'12 vai trò · 24 agent · kiến trúc đề xuất',24,M)
  else:
   box(100,205,320,80,'Task Queue');arrow((420,245),(480,245));box(480,205,320,80,'Model Router')
   for i,a in enumerate(['SpikingBrain','Coding LLM','Local SLM']):box(110+i*390,365,280,75,a);arrow((640,285),(250+i*390,365))
   box(320,495,640,65,'Quality Gate · Review / Repair',A)
 d.rounded_rectangle((46,600,1234,699),radius=12,fill='#08121d',outline=D,width=2);lines=[];buf=''
 for w in q['text'].split():
  s=(buf+' '+w).strip()
  if d.textlength(s,font=font(26))>1100 and buf:lines.append(buf);buf=w
  else:buf=s
 if buf:lines.append(buf)
 for j,l in enumerate(lines):text(640,650+(j-(len(lines)-1)/2)*32,l,26,P)
 return im

def render(cues):
 # State changes use actual phrase cue boundaries. Repeat frames at delivery FPS.
 manifest=T/'frames.ffconcat'; duration=cues[-1]['end']; rows=['ffconcat version 1.0'];last=None
 for i,q in enumerate(cues):
  dt=(q['end']-q['start'])/2
  for phase in (0,1):
   last=T/f'{i:04}-{phase}.png';graphic(q,phase).save(last);rows.extend([f"file '{last.name}'",f'duration {dt:.9f}'])
 rows.append(f"file '{last.name}'");manifest.write_text('\n'.join(rows)+'\n')
 out=O/'SpikingBrain-offline-review.mp4';run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',manifest,'-i',O/'SpikingBrain.wav','-vf','fps=30,scale=1920:1080:flags=bilinear,format=yuv420p','-c:v','libx264','-preset','ultrafast','-crf','27','-threads','4','-c:a','aac','-b:a','128k','-movflags','+faststart','-t',f'{duration:.6f}',out])
 # Remux the full source narration independently to avoid concat timestamp clipping.
 fixed=O/'SpikingBrain-fixed.mp4';run(['ffmpeg','-hide_banner','-v','error','-y','-i',out,'-i',O/'SpikingBrain.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',fixed]);fixed.replace(out)
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));(O/'ffprobe.json').write_text(json.dumps(data,indent=2));(O/'SHA256.txt').write_text(hashlib.file_digest(out.open('rb'),'sha256').hexdigest()+'  '+out.name+'\n');print('FINISHED',duration,flush=True)
if __name__=='__main__':
 cues=prepare();print('Narration duration',cues[-1]['end'],'cues',len(cues),flush=True)
 if '--audio-only' not in sys.argv:render(cues)
