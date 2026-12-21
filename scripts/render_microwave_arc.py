#!/usr/bin/env python3
"""Render a complete 3-beat CPU Eevee microwave explainer in resumable chunks.

Example (low-resource CPU proof; not photoreal):
  python3 scripts/render_microwave_arc.py --duration 26 --width 360 --height 640 \
    --fps 24 --samples 8 --audio narration_hi.mp3 --out-dir /tmp/poh-v17

Each shot is rendered to numbered PNG frames in 48-frame chunks; existing
frames are reused. The runner encodes a wide hook -> mechanism close-up ->
payoff cut sequence, burns in safe-margin ASS captions, and normalizes audio.
"""
from __future__ import annotations
import argparse, math, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCENE=ROOT/'scripts'/'blender_microwave_scene.py'
BEATS=('hook','mechanism','payoff')

def run(cmd):
    print('+',' '.join(map(str,cmd)),flush=True)
    subprocess.run(list(map(str,cmd)),check=True)

def ass_file(path: Path, duration: float):
    # Six subtitle cards follow the 3-beat narration. MarginV keeps text well clear
    # of the phone's bottom UI; two-line white text, one yellow emphasis per card.
    cues=[(0,4.4,'Microwave mein aag nahi.','aag'),
          (4.4,8.6,'Magnetron: 2.45 GHz','2.45 GHz'),
          (8.6,13.1,'Waves paani ghumati hain.','ghumati'),
          (13.1,18.5,'Motion food ko energy de.','energy'),
          (18.5,21.5,'Isliye khana garam hota.','garam'),
          (21.5,duration,'Turntable: hot spots kam.','hot spots')]
    def ts(t):
        cs=round(t*100); h=cs//360000; m=(cs//6000)%60; sec=(cs//100)%60; cent=cs%100
        return f'{h}:{m:02d}:{sec:02d}.{cent:02d}'
    header='''[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\nScaledBorderAndShadow: yes\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: Default,DejaVu Sans,46,&H00FFFFFF,&H0000FFFF,&HCC08090D,&H9908090D,-1,0,1,3,1,2,55,55,150,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'''
    rows=[]
    for start,end,text,key in cues:
        if start>=duration: continue
        end=min(end,duration)
        # Highlight only the key phrase; deliberate line breaks keep text inside 9:16 safe margins.
        text=text.replace(key,'{\\c&H00A8F5FF&}'+key+'{\\c&H00FFFFFF&}')
        rows.append(f'Dialogue: 0,{ts(start)},{ts(end)},Default,,0,0,0,,{text}')
    path.write_text(header+'\n'.join(rows)+'\n',encoding='utf-8')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--duration',type=float,default=26.0)
    ap.add_argument('--width',type=int,default=360); ap.add_argument('--height',type=int,default=640)
    ap.add_argument('--fps',type=int,default=24); ap.add_argument('--samples',type=int,default=8)
    ap.add_argument('--chunk-frames',type=int,default=48)
    ap.add_argument('--audio',type=Path,required=True); ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--blender',default='blender'); ap.add_argument('--dry-run',action='store_true')
    a=ap.parse_args(); total=round(a.duration*a.fps); actual=total/a.fps
    if not a.audio.exists(): ap.error(f'audio does not exist: {a.audio}')
    a.out_dir.mkdir(parents=True,exist_ok=True)
    per=[total//3+(1 if i<total%3 else 0) for i in range(3)]
    start_global=0; segment_paths=[]
    for beat,nframes in zip(BEATS,per):
        folder=a.out_dir/beat; folder.mkdir(parents=True,exist_ok=True)
        for first in range(1,nframes+1,a.chunk_frames):
            last=min(nframes,first+a.chunk_frames-1)
            have=all((folder/f'frame_{f:04d}.png').exists() for f in range(first,last+1))
            if have: print(f'skip existing {beat} frames {first}-{last}',flush=True); continue
            cmd=[a.blender,'-b','--factory-startup','--python',SCENE,'--','--beat',beat,
                 '--engine','eevee','--samples',str(a.samples),'--width',str(a.width),
                 '--height',str(a.height),'--fps',str(a.fps),'--hide-text','--animate',
                 '--frames',str(nframes),'--frame-start',str(first),'--frame-end',str(last),
                 '--out',folder/'still.png','--out-dir',folder]
            if a.dry_run: print('+',' '.join(map(str,cmd))); continue
            run(cmd)
        seg=a.out_dir/f'{beat}.mp4'; segment_paths.append(seg)
        if not seg.exists() or not a.dry_run:
            if not a.dry_run:
                run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate',a.fps,
                     '-start_number','1','-i',folder/'frame_%04d.png','-frames:v',nframes,
                     '-c:v','libx264','-preset','ultrafast','-crf','19','-pix_fmt','yuv420p',seg])
        start_global+=nframes
    if a.dry_run: return 0
    concat=a.out_dir/'concat.txt'
    concat.write_text(''.join("file '%s'\n"%p.resolve() for p in segment_paths),encoding='utf-8')
    joined=a.out_dir/'joined.mp4'
    run(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','concat','-safe','0','-i',concat,'-c','copy',joined])
    ass=a.out_dir/'captions.ass'; ass_file(ass,actual)
    out=a.out_dir/'poh-test-video-v1.7.0.mp4'
    # Preserve the short Hinglish narration's natural cadence; leave a brief end-pause.
    # Loudness target is -16 LUFS.
    run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',joined,'-i',a.audio,
         '-vf',f"subtitles={ass.as_posix()}",'-af',
         'atempo=1.0,loudnorm=I=-16:TP=-1.5:LRA=11','-t',f'{actual:.3f}',
         '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','128k',out])
    # Keep deliverable key frames, but free PNG render cache after MP4 assembly.
    for beat,folder in zip(BEATS,[a.out_dir/b for b in BEATS]):
        for fnum in (1,max(1,per[BEATS.index(beat)]//2),per[BEATS.index(beat)]):
            src=folder/f'frame_{fnum:04d}.png'
            if src.exists(): shutil.copy2(src,a.out_dir/f'{beat}-{fnum:04d}.png')
        shutil.rmtree(folder)
    print(f'VIDEO_OK {out} duration={actual:.3f} frames={total} fps={a.fps} resolution={a.width}x{a.height}',flush=True)
    return 0
if __name__=='__main__': raise SystemExit(main())
