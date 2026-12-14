"""Mide todos los fotogramas decodificados, conservando sus PTS."""
import subprocess as sp,sys,csv,numpy as np
src,dst=sys.argv[1:]
pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','default=noprint_wrappers=1',src],text=True)
times=[float(l.split('=')[1]) for l in pts.splitlines() if l.startswith('best_effort_timestamp_time=')]
with open(dst,'x',newline='') as out,sp.Popen(['ffmpeg','-v','error','-i',src,'-map','0:v:0','-vf','scale=108:192:flags=area','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as p:
 w=csv.writer(out);w.writerow(['frame','PTS_s','delta_RGB','R','G','B'])
 prev=None
 for i,t in enumerate(times):
  a=np.frombuffer(p.stdout.read(108*192*3),np.uint8).reshape(192,108,3).astype(float)
  w.writerow([i,t,0 if prev is None else round(abs(a-prev).mean(),3),*a.mean((0,1)).round(2)])
  prev=a
 if p.stdout.read() or p.wait() or not times:raise RuntimeError('Revisar PTS y decodificación')
