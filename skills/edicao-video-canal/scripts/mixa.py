import json,subprocess,sys
T=json.load(open('timeline.json'))
ev=[]  # (tempo, arquivo, volume)
for a,b,small,big,size in T['emph']:
    ev.append((a+0.05,'whoosh',0.16))
o=T['open']; ev+= [(o[0]-0.3,'swell',0.22),(o[2],'chime',0.10),(o[3],'pop',0.18)]
v=T['verse1']; ev+= [(v['in']-0.5,'swell',0.22),(v['in']+0.7,'chime',0.10),(v['page2'],'whoosh',0.14)]
v=T['verse2']; ev+= [(v['in']-0.5,'swell',0.22),(v['in']+0.7,'chime',0.10)]
for st in ('stage1','stage2'):
    s=T[st]; ev+= [(s['in'],'whoosh',0.18),(s['out'],'whoosh',0.14)]
    ev+= [(x-0.05,'pop',0.22) for x in s['items']]
ev+= [(T['amen'][0],'chime',0.12)]
u=T['outro']; ev+= [(u[0]+0.15+i*0.35,'pop',0.2) for i in range(3)]
ev.sort()
inputs=['-i','../bruto/V1.MP4','-i','audio/musica.wav']
files={}
for name in ['whoosh','pop','chime','swell']:
    files[name]=len(inputs)//2; inputs+=['-i',f'audio/{name}.wav']
fc=['[0:a]aresample=48000,highpass=f=80,afftdn=nr=8:nf=-45,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=200:makeup=2,volume=4.5dB[voz]',
    '[1:a]aresample=48000,volume=-18dB,atrim=0:%.3f[mus]'%T['D']]
# sfx: split each source as needed
from collections import Counter
cnt=Counter(e[1] for e in ev)
for name,n in cnt.items():
    fc.append(f'[{files[name]}:a]aresample=48000,asplit={n}'+''.join(f'[{name}{i}]' for i in range(n)))
idx=Counter(); labs=[]
for k,(t,name,vol) in enumerate(ev):
    i=idx[name]; idx[name]+=1
    ms=int(max(0,t)*1000)
    fc.append(f'[{name}{i}]volume={vol},adelay={ms}|{ms}[e{k}]'); labs.append(f'[e{k}]')
fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0[sfx]')
fc.append('[voz][mus][sfx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex',';'.join(fc),'-map','[out]','-c:a','aac','-b:a','256k','-ar','48000','out/som.m4a']
subprocess.run(cmd,check=True); print(len(ev),'efeitos')
