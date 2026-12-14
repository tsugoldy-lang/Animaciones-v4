"""Foley sintético del saludo. Python + NumPy."""
import wave,sys
from pathlib import Path
import numpy as np
rate=48000
rng=np.random.default_rng(25)
audio=np.zeros((rate*10,2))
def hit(frame,freq,decay,gain,noise=0,pan=0):
 i=round((frame-1)*rate/30)
 t=np.arange(min(int(rate*decay*7),len(audio)-i))/rate
 tone=np.sin(2*np.pi*freq*t)+.22*np.sin(2*np.pi*2.01*freq*t)
 n=rng.normal(size=len(t))
 n=np.diff(n,prepend=0)*.44
 sound=((1-noise)*tone+noise*n)*np.exp(-t/decay)*np.minimum(1,t*2000)*gain
 audio[i:i+len(t)]+=sound[:,None]*np.array([1-pan,1+pan])
for delay,pan in [(0,-.32),(4,.32)]:
 for f in [16,31,46,61]:
  hit(f+delay,95+delay*8,.043,.19,.18,pan)
  hit(f+delay+.8,235,.017,.09,.55,pan)
for f,hz in [(39,660),(43,880),(95,1046.5),(99,1318.5),(103,1568)]:
 hit(f,hz,.105,.072)
for f in [92,92.24,92.55]:
 hit(f,510,.016,.43,.93)
hit(92,202,.055,.23,.36)
hit(93.8,560,.045,.08,.95)
# Acentuar cada aterrizaje y el último gesto sin tapar el choque.
for f in (101,125,129,142,146):
 hit(f,116,.052,.145,.34)
 hit(f+.63,195,.031,.08,.54)
for f,hz in [(52,784),(56,988),(115,988),(119,1318.5),(134,1174.66),(138,1568),(142,1975.53)]:
 hit(f,hz,.084,.046)
# Segundo acto: saltos alternos, segundo choque y acorde final.
S=171
for f in (186,190,216,220,235,239):
 hit(f,116,.052,.145,.34);hit(f+.63,195,.031,.08,.54)
for f,hz in [(172,784),(176,988),(202,880),(206,1174.66),(224,1046.5),(228,1318.5)]:
 hit(f,hz,.084,.05)
for f in [92,92.24,92.55]:hit(f+S,510,.016,.43,.93)
hit(92+S,202,.055,.23,.36);hit(93.8+S,560,.045,.08,.95)
hit(101+S,116,.052,.145,.34)
for f,hz in [(95+S,1046.5),(99+S,1318.5),(103+S,1568)]:hit(f,hz,.105,.072)
for hz in (1046.5,1318.5,1568,2093):hit(284,hz,.4,.05)
with wave.open(str(Path(sys.argv[1])/'saludo.wav'),'wb') as w:
 w.setparams((2,2,rate,0,'NONE','NONE'))
 w.writeframes((audio*.86/np.max(np.abs(audio))*32767).astype('<i2').tobytes())
