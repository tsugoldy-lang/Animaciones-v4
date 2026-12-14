"""Añade cuatro barridos estéreo al foley de la oficina."""
import sys,wave,numpy as np
from pathlib import Path
src,out=map(Path,sys.argv[1:])
with wave.open(str(src),'rb') as wav:
 rate=wav.getframerate()
 assert wav.getnchannels()==2 and wav.getsampwidth()==2
 signal=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').reshape(-1,2)/32768.
rng=np.random.default_rng(13)
t=np.arange(len(signal))/rate
for frame,width,direction,vol in [(19,.15,1,.052),(98,.19,-1,.034),(166,.115,1,.046),(248,.23,-1,.03)]:
 u=(t-(frame-1)/60)/width
 pan=np.tanh(u)*direction*.72
 air=rng.normal(size=len(t))
 def smooth(n):
  win=np.hanning(n)
  return np.convolve(air,win/win.sum(),mode='same')
 sound=(smooth(65)-smooth(270))*np.exp(-u*u*.5)*vol*6
 signal+=sound[:,None]*np.column_stack((1-pan,1+pan))
with wave.open(str(out),'wb') as wav:
 wav.setparams((2,2,rate,0,'NONE','NONE'))
 wav.writeframes((np.clip(signal,-1,1)*32767).astype('<i2').tobytes())
