#!/usr/bin/env python3
"""Gera um vídeo horizontal de apresentação Waca apenas com capturas reais.
Execução isolada do workflow da branch, não usa banco, contas ou segredos."""
from pathlib import Path
import subprocess, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "media/waca-beta-demonstracao.mp4"
COVER = ROOT / "img/secao-projetos/waca/beta/waca-beta-capa.webp"
DEST = ROOT / "media/waca-beta-demonstracao.mp4"
WORK = Path(tempfile.mkdtemp(prefix="waca-video-"))
W, H = 1280, 720
INK, GREEN, MUTED = (32,48,42), (33,96,68), (81,105,96)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)

def run(*args):
    subprocess.run([get_ffmpeg_exe(),"-hide_banner","-loglevel","error","-y",*map(str,args)],check=True)

def background():
    im = Image.new("RGBA",(W,H),(247,250,248,255))
    d=ImageDraw.Draw(im)
    d.ellipse((-245,-310,390,330),fill=(159,220,176,55))
    d.ellipse((1065,530,1530,980),fill=(151,213,183,66))
    d.ellipse((1005,-340,1640,110),fill=(218,241,226,100))
    return im

def scene(i,section,headline,desc,tag):
    im=background();d=ImageDraw.Draw(im)
    d.ellipse((70,44,91,65),fill=GREEN)
    d.text((101,38),"Waca",font=font(31,True),fill=INK)
    d.text((204,47),"DEMONSTRAÇÃO DO PRODUTO",font=font(13,True),fill=MUTED)
    d.line((68,88,1206,88),fill=(216,230,219),width=2)
    d.rounded_rectangle((72,147,226,181),radius=17,fill=(222,241,227))
    d.text((91,157),f"ETAPA {i:02d} / 05",font=font(15,True),fill=GREEN)
    d.text((70,211),section.upper(),font=font(19,True),fill=GREEN)
    d.text((70,260),headline,font=font(39,True),fill=INK)
    words=desc.split();lines=[];cur=""
    for word in words:
        trial=(cur+" "+word).strip()
        if len(trial)>36 and cur:
            lines.append(cur);cur=word
        else:cur=trial
    if cur:lines.append(cur)
    for j,line in enumerate(lines):
        d.text((72,347+32*j),line,font=font(21),fill=MUTED)
    d.rounded_rectangle((70,594,513,644),radius=19,fill=(237,246,239))
    d.ellipse((88,611,100,623),fill=(54,137,83))
    d.text((108,607),tag,font=font(14,True),fill=GREEN)
    d.text((71,675),"CAPTURA REAL · DADOS FICTÍCIOS",font=font(12,True),fill=(105,126,112))
    shadow=Image.new("RGBA",(W,H));sd=ImageDraw.Draw(shadow)
    sd.rounded_rectangle((660,38,1196,702),radius=25,fill=(0,0,0,70))
    shadow=shadow.filter(ImageFilter.GaussianBlur(14))
    im=Image.alpha_composite(im,shadow)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((660,35,1192,697),radius=25,fill=(255,255,255),outline=(206,225,212),width=2)
    d.rounded_rectangle((675,51,1175,662),radius=7,fill=(249,251,249))
    d.ellipse((916,676,922,682),fill=(154,183,164))
    path=WORK / f"scene{i}.png";im.convert("RGB").save(path)
    return path

def cover(title, subtitle, name):
    im=Image.open(COVER).convert("RGB").resize((W,H),Image.Resampling.LANCZOS).convert("RGBA")
    overlay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(overlay)
    d.rounded_rectangle((52,588,548,671),radius=23,fill=(255,255,255,230))
    d.text((75,600),title,font=font(21,True),fill=GREEN)
    d.text((75,630),subtitle,font=font(16),fill=MUTED)
    im=Image.alpha_composite(im,overlay).convert("RGB")
    path=WORK / name;im.save(path,quality=93)
    return path

def encode_still(img,idx):
    path=WORK / f"part{idx}.mp4"
    run("-loop","1","-framerate","25","-i",img,"-t","1.56",
        "-an","-c:v","libx264","-preset","fast","-crf","22",
        "-pix_fmt","yuv420p","-r","25",path)
    return path

def encode_scene(img,idx,start):
    path=WORK / f"part{idx}.mp4"
    run("-ss",start,"-i",SRC,"-loop","1","-framerate","25","-i",img,
        "-filter_complex",
        "[0:v]fps=25,scale=500:611:flags=lanczos,setsar=1[ui];"
        "[1:v][ui]overlay=x=675:y=51:shortest=1,format=yuv420p[out]",
        "-map","[out]","-t","4.16","-an","-c:v","libx264",
        "-preset","fast","-crf","22","-pix_fmt","yuv420p","-r","25",path)
    return path

try:
    clips=[encode_still(cover("DEMONSTRAÇÃO DO BETA","Telas reais · dados de exemplo","intro.jpg"),0)]
    sections=[
      ("Início","Tudo em um só lugar","Waquinhas, Rats e Acertos em uma visão integrada.","Grupos e vencimentos","0"),
      ("Waquinhas","Arrecadação coletiva","Acompanhe metas, participantes e valores contribuídos.","R$ 570 arrecadados de R$ 900","5.1"),
      ("Contribuições","Histórico de pagamentos","Consulte as cotas e os pagamentos registrados no grupo.","Cotas e contribuições","10.1"),
      ("Rats","Rateio de despesas","Divida os gastos e veja o saldo de cada participante.","R$ 360 em despesas do grupo","17.1"),
      ("Acertos","A pagar e receber","Organize compromissos, parcelas e pagamentos parciais.","Acertos e vencimentos","28.0"),
    ]
    for i, (area,headline,desc,tag,start) in enumerate(sections,1):
        clips.append(encode_scene(scene(i,area,headline,desc,tag),i,start))
    clips.append(encode_still(cover("WACA · DEMONSTRAÇÃO","Waquinhas · Rats · Acertos","outro.jpg"),6))
    graph=(
      "[0:v][1:v]xfade=transition=fade:duration=0.28:offset=1.28[v01];"
      "[v01][2:v]xfade=transition=fade:duration=0.28:offset=5.16[v02];"
      "[v02][3:v]xfade=transition=fade:duration=0.28:offset=9.04[v03];"
      "[v03][4:v]xfade=transition=fade:duration=0.28:offset=12.92[v04];"
      "[v04][5:v]xfade=transition=fade:duration=0.28:offset=16.80[v05];"
      "[v05][6:v]xfade=transition=fade:duration=0.28:offset=20.68,format=yuv420p[out]"
    )
    output=WORK / "edited.mp4"
    cmd=[]
    for clip in clips:cmd+=["-i",str(clip)]
    run(*cmd,"-filter_complex",graph,"-map","[out]","-an",
        "-c:v","libx264","-preset","slow","-crf","22","-pix_fmt","yuv420p",
        "-movflags","+faststart","-r","25",output)
    shutil.copyfile(output,DEST)
    print("CREATED",DEST,"bytes",DEST.stat().st_size)
finally:
    shutil.rmtree(WORK,ignore_errors=True)
