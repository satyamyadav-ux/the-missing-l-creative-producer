# Original generative sound design. No sampled music or copyrighted material.
import math, wave, struct
from pathlib import Path
R=24000
out=Path(__file__).parent/'score.wav'
cuts=[0,3,7,11,15,19,23,27]
chords=[(55,82.41,110,138.59),(49,73.42,98,123.47),(65.41,98,130.81,164.81),(55,82.41,110,146.83)]
notes=[(0.15,220),(3.13,329.63),(7.28,392),(11.50,523.25),(15.17,440),(19.25,659.25),(23.12,523.25),(27.30,739.99),(28.0,987.77)]
data=bytearray()
for n in range(30*R):
 t=n/R
 vol=min(1,t/.5,(30-t)/.9)
 c=chords[min(3,int(t/7.5))]
 pad=sum(math.sin(2*math.pi*f*t + .13*math.sin(t*.4+i))*.018 for i,f in enumerate(c))
 bass=math.sin(2*math.pi*c[0]*t)*.07*(.6+.4*math.sin(2*math.pi*t*.5)**2)
 pulse=0
 for start,f in notes:
  dt=t-start
  if 0<=dt<1.6:
   pulse+=(math.sin(2*math.pi*f*dt)+.33*math.sin(2*math.pi*f*2*dt))*.082*math.exp(-3.5*dt)*min(1,dt/.025)
 for cut in cuts[1:]:
  dt=t-cut
  if -.32<=dt<=.4:
   env=math.exp(-((dt+.06)/.15)**2)
   pulse+= math.sin(2*math.pi*(820*dt-400*dt*dt))*.021*env
  if 0<=dt<.3:
   pulse+=math.sin(2*math.pi*(65*dt-30*dt*dt))*.065*math.exp(-dt*19)
 waveval=max(-.95,min(.95,(pad+bass+pulse)*vol))
 data.extend(struct.pack('<h',int(waveval*32767)))
with wave.open(str(out),'wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes(data)
print(out)
