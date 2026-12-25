import json,sys,warnings,numpy as np,subprocess,os,re
warnings.filterwarnings("ignore")
from piper import PiperVoice, SynthesisConfig
import soundfile as sf, sherpa_onnx
from eps import EP
T=os.environ.get('VOICES',os.path.join(os.path.dirname(os.path.abspath(__file__)),'voices'))+'/'; V={k:PiperVoice.load(f'{T}{n}/ru_RU-{n}-medium.onnx') for k,n in (('A','dmitri'),('S','denis'))}
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder='asr/encoder.int8.onnx',decoder='asr/decoder.onnx',joiner='asr/joiner.int8.onnx',tokens='asr/tokens.txt')
norm=lambda s:re.sub('[^а-я ]','',s.lower().replace('ё','е').replace('\u0301',''))
import difflib
for e in (sys.argv[1:] or EP):
    os.makedirs('wav/'+e,exist_ok=True)
    for i,l in enumerate(EP[e]):
        best=None
        for k in range(5): # several takes, keep the clearest
            a=np.concatenate([c.audio_float_array for c in V[l[0]].synthesize(l[1],SynthesisConfig(length_scale=1.03 if l[0]=='A' else 1.0,noise_scale=.62,noise_w_scale=.75))]); nz=np.where(abs(a)>.012)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]
            s=R.create_stream(); s.accept_waveform(22050,a); R.decode_stream(s); q=difflib.SequenceMatcher(None,norm(s.result.text),norm(l[1])).ratio()
            if not best or q>best[0]: best=(q,a,s.result.text)
        sf.write('tmp.wav',best[1],22050); p=.80 if l[0]=='A' else .87
        subprocess.run(f'ffmpeg -v error -y -i tmp.wav -af "rubberband=pitch={p}:formant=shifted:pitchq=quality,highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2,apad=pad_dur=0.05" -ar 22050 wav/{e}/{i:02d}.wav',shell=True,check=True)
        print('LOW' if best[0]<.8 else 'ok ',e,i,round(best[0],2),best[2],'|',' '.join(''.join(x) for x in V[l[0]].phonemize(l[1])))
