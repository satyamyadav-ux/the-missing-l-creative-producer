import onnxruntime as rt, numpy as np, json, os, importlib.util
spec=importlib.util.find_spec("kokoro_onnx"); DEFAULT_VOCAB=json.load(open(os.path.join(os.path.dirname(spec.origin),"config.json")))["vocab"]
import soundfile as sf, subprocess, pathlib
D=pathlib.Path(__file__).parent; voice=D/'voice';voice.mkdir(exist_ok=True)
opts=rt.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;opts.graph_optimization_level=rt.GraphOptimizationLevel.ORT_ENABLE_BASIC
print('Loading local male voice model',flush=True)
sess=rt.InferenceSession(os.environ.get('KOKORO_MODEL','/tmp/missing-l-kokoro/model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
styles=np.load(os.environ.get('KOKORO_VOICES','/tmp/missing-l-kokoro/voices.bin'))['am_michael']; print('Model ready',flush=True)
def voice_samples(ph):
 tokens=[DEFAULT_VOCAB[c] for c in ph if c in DEFAULT_VOCAB];st=styles[len(tokens)]
 names=[i.name for i in sess.get_inputs()]
 feed={'tokens':np.array([[0,*tokens,0]],dtype=np.int64),'style':st,'speed':np.array([1.03],np.float32)}
 if 'input_ids' in names:feed['input_ids']=feed.pop('tokens');feed['speed']=np.array([1.03],np.int32)
 return sess.run(None,feed)[0].reshape(-1),24000
lines=[
("It’s almost midnight. Someone texts your business.",3),
("His daughter’s birthday is tomorrow. He’s spotted a typo.",4),
("The cake says Mia. It should say Mila.",4),
("Your WhatsApp assistant checks the order. There’s still time.",4),
("He confirms the spelling. The bakery ticket updates.",4),
("At six, the baker sees the right name.",4),
("At the party, nobody knows about the missing L.",4),
("Always within reach. Even at midnight.",3)]
phonemes=[
"ɪts ɔlmˈoʊst mˈɪdnaɪt. sˈʌmwʌn tˈɛksts jɔɹ bˈɪznəs.",
"hɪz dˈɔɾɚz bˈɜɹθdeɪ ɪz təmˈɑɹoʊ. hiz spˈɑɾɪd ə tˈaɪpoʊ.",
"ðə kˈeɪk sˈɛz mˈiə. ɪt ʃʊd sˈeɪ mˈilə.",
"jɔɹ wˈɑtsæp əsˈɪstənt tʃˈɛks ði ˈɔɹdɚ. ðɛɹz stˈɪl tˈaɪm.",
"hi kənfˈɜɹmz ðə spˈɛlɪŋ. ðə bˈeɪkɚi tˈɪkɪt ʌpdˈeɪts.",
"æt sˈɪks, ðə bˈeɪkɚ siz ðə ɹˈaɪt nˈeɪm.",
"æt ðə pˈɑɹɾi, nˈoʊbədi nˈoʊz əbˈaʊt ðə mˈɪsɪŋ ˈɛl.",
"ˈɔlweɪz wɪðˈɪn ɹˈitʃ. ˈivən æt mˈɪdnaɪt."]
for i,(line,dur) in enumerate(lines):
 a=voice/f'raw-{i}.wav'; w=voice/f'{i}.wav'
 samples,sr=voice_samples(phonemes[i]);sf.write(a,samples,sr)
 media=len(samples)/sr;factor=max(1,media/(dur-.23))
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(a),'-af',f'atempo={factor},adelay=90,apad,atrim=duration={dur},afade=t=out:st={dur-.11}:d=0.11','-ar','48000','-ac','2',str(w)],check=True)
 print(i,round(media,2),'->',dur,flush=True)
(voice/'concat.txt').write_text(''.join(f"file '{i}.wav'\n" for i in range(8)))
score=D/'score.wav'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(voice/'concat.txt'),'-i',str(score),'-filter_complex','[0:a]volume=1.20[v];[1:a]volume=0.5,aresample=48000[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.93','-t','30','-c:a','aac','-b:a','192k',str(D/'soundtrack.m4a')],check=True)
