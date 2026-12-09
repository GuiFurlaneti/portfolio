#!/usr/bin/env python3
"""Build approved Waca portfolio video from original beta footage (synthetic data)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import subprocess, os
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ["WACA_MEDIA_ROOT"])
SRC=ROOT/"WACA-PORTFOLIO-19-demonstracao.mp4"
COVER=ROOT/"imagegen.png"
OUT=ROOT/"Waca_Demonstracao_Profissional_V2.mp4"
WORK=HERE/"render_pro_v2"
FRAME=(1920,1080)
FPS=24
def run(args):
    subprocess.run([str(x) for x in args],check=True)
def font(sz,bold=False):
    paths=[
      '/usr/share/fonts/truetype/lato/Lato-Heavy.ttf' if bold else '/usr/share/fonts/truetype/lato/Lato-Regular.ttf',
      '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf']
    for p in paths:
        if Path(p).exists():return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def cover_slide(closing=False):
    im=Image.open(COVER).convert('RGB').resize(FRAME,Image.Resampling.LANCZOS)
    overlay=Image.new('RGBA',FRAME,(0,0,0,0))
    d=ImageDraw.Draw(overlay)
    d.rounded_rectangle((710,954,1210,1016),radius=31,fill=(16,40,31,185))
    title='FIM DA DEMONSTRAÇÃO' if closing else 'WACA  ·  DEMONSTRAÇÃO'
    bb=d.textbbox((0,0),title,font=font(25,True))
    d.text((960-(bb[2]-bb[0])/2,965),title,font=font(25,True),fill=(255,255,255))
    return Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
def scene_slide(idx,shot,tag,title,body,details):
    im=Image.new('RGB',FRAME,'#F9FCF9')
    decor=Image.new('RGBA',FRAME,(0,0,0,0))
    dd=ImageDraw.Draw(decor)
    dd.ellipse((-630,-570,650,480),fill=(186,229,196,123))
    dd.ellipse((1630,770,2390,1570),fill=(187,229,212,112))
    decor=decor.filter(ImageFilter.GaussianBlur(48))
    im=Image.alpha_composite(im.convert('RGBA'),decor).convert('RGB')
    d=ImageDraw.Draw(im)
    d.text((130,86),'Waca',font=font(40,True),fill='#182F25')
    d.text((130,140),'GESTÃO DE FUNDOS COLETIVOS',font=font(22,True),fill='#62776A')
    d.line((130,200,1780,200),fill='#DCEAE0',width=2)
    d.rounded_rectangle((130,306,450,358),radius=26,fill='#E4F4E9')
    d.text((157,319),tag.upper(),font=font(25,True),fill='#33764C')
    d.text((130,425),title,font=font(76,True),fill='#1B3025')
    y=546
    for ln in body:
        d.text((132,y),ln,font=font(39,False),fill='#4E6A5C')
        y+=56
    d.text((132,735),details,font=font(28,False),fill='#526F61')
    modes=['Vaquinha','Rateio','Acertos'];x=130
    for m in modes:
        w={'Vaquinha':177,'Rateio':146,'Acertos':157}[m]
        current=((tag=='Vaquinha' or tag=='Contribuições') and m=='Vaquinha') or (tag=='Rateio' and m=='Rateio') or (tag=='Acertos' and m=='Acertos')
        d.rounded_rectangle((x,840,x+w,894),radius=25,fill='#286747' if current else '#EDF4EF',outline=None if current else '#CDDCD1',width=2)
        bb=d.textbbox((0,0),m,font=font(24,True));tw=bb[2]-bb[0]
        d.text((x+(w-tw)/2,856),m,font=font(24,True),fill='white' if current else '#536D5C')
        x+=w+13
    d.line((130,970,1780,970),fill='#DCEAE0',width=2)
    d.text((130,996),'CAPTURAS REAIS DO BETA  /  DADOS FICTÍCIOS',font=font(22),fill='#6A8173')
    d.text((1693,996),f'{idx:02d} / 05',font=font(22,True),fill='#6A8173')
    shot=shot.convert('RGB')
    innerh=828
    innerw=round(innerh*shot.width/shot.height)
    shot=shot.resize((innerw,innerh),Image.Resampling.LANCZOS)
    left,top=1028,113;b=17
    shadow=Image.new('RGBA',FRAME,(0,0,0,0))
    sd=ImageDraw.Draw(shadow)
    sd.rounded_rectangle((left+20,top+23,left+innerw+2*b+20,top+innerh+2*b+23),radius=43,fill=(29,58,39,102))
    shadow=shadow.filter(ImageFilter.GaussianBlur(35))
    im=Image.alpha_composite(im.convert('RGBA'),shadow)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((left,top,left+innerw+2*b,top+innerh+2*b),radius=43,fill='#202B26')
    mask=Image.new('L',(innerw,innerh),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,innerw-1,innerh-1),radius=25,fill=255)
    im.paste(shot,(left+b,top+b),mask)
    return im.convert('RGB')
def main():
    WORK.mkdir(parents=True,exist_ok=True)
    slides=WORK/'slides';slides.mkdir(exist_ok=True)
    frames=WORK/'frames';frames.mkdir(exist_ok=True)
    for idx,t in enumerate([2.0,9.0,15.2,21.9,29.2],start=1):
        f=frames/f'{idx:02d}.png'
        if not f.exists():run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(t),'-i',SRC,'-frames:v','1',f])
    shots=sorted(frames.glob('*.png'))
    scenes=[
      ('Início','Seus grupos','em um só lugar','Acompanhe tudo em um só painel'),
      ('Vaquinha','Arrecadações','e metas claras','Contribuições e progresso em tempo real'),
      ('Contribuições','Pagamentos','sob controle','Histórico dentro da Vaquinha'),
      ('Rateio','Despesas','compartilhadas','Divisão de gastos e saldos individuais'),
      ('Acertos','Valores a pagar','e a receber','Compromissos e pagamentos')
    ]
    cover_slide(False).save(slides/'00.png',compress_level=2)
    for n,(tag,title1,title2,detail) in enumerate(scenes,1):
        scene_slide(n,Image.open(shots[n-1]),tag,title1,[title2],detail).save(slides/f'{n:02d}.png',compress_level=2)
    cover_slide(True).save(slides/'06.png',compress_level=2)
    durations=[2.5]+[4.5]*5+[2.5]
    clips=[]
    for i,(duration) in enumerate(durations):
        path=slides/f'{i:02d}.png'
        clip=WORK/f'clip-{i:02d}.mp4'
        filt=f"zoompan=z='min(zoom+0.00010,1.014)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={FRAME[0]}x{FRAME[1]}:fps={FPS},format=yuv420p"
        run(['ffmpeg','-hide_banner','-loglevel','warning','-y','-loop','1','-framerate',str(FPS),'-i',str(path),'-vf',filt,'-frames:v',str(round(duration*FPS)),'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),str(clip)])
        clips.append(clip)
    import cv2,math
    from collections import deque
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','bgr24','-s',f'{FRAME[0]}x{FRAME[1]}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT)]
    encoder=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    blend_frames=18; frames_written=0;tail=[]
    try:
        for idx,path in enumerate(clips):
            cap=cv2.VideoCapture(str(path))
            if not cap.isOpened():raise RuntimeError(f'Cannot open {path}')
            if idx:
                for k in range(blend_frames):
                    ok,frame=cap.read()
                    if not ok:raise RuntimeError('Short transition head')
                    alpha=0.5-0.5*math.cos(math.pi*(k+0.5)/blend_frames)
                    blended=cv2.addWeighted(tail[k],1-alpha,frame,alpha,0)
                    encoder.stdin.write(blended.tobytes());frames_written+=1
            buf=deque()
            while True:
                ok,frame=cap.read()
                if not ok:break
                buf.append(frame)
                if len(buf)>blend_frames:
                    cur=buf.popleft()
                    encoder.stdin.write(cur.tobytes());frames_written+=1
            cap.release();tail=list(buf)
        for frame in tail:
            encoder.stdin.write(frame.tobytes());frames_written+=1
    finally:
        encoder.stdin.close()
        if encoder.wait()!=0:raise RuntimeError('Encode failed')
    if frames_written!=552:raise RuntimeError(f'Frame count mismatch: {frames_written}')
    print('OUTPUT',OUT,'bytes',OUT.stat().st_size)
if __name__=='__main__':main()
