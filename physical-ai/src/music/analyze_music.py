import sys, numpy as np, librosa
for f in sys.argv[1:]:
    y, sr = librosa.load(f, sr=22050, mono=True)
    dur = len(y)/sr
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(beats, sr=sr)
    rms = librosa.feature.rms(y=y, hop_length=sr//2)[0]  # per 0.5s
    db = 20*np.log10(rms+1e-6)
    # per 2s windows energy string
    per2 = [db[i:i+4].mean() for i in range(0, len(db), 4)]
    mx = max(per2)
    bars = ''.join(' .:-=+*#%@'[max(0,min(9,int((v-mx+30)/3)))] for v in per2)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    print(f"{f}: dur {dur:.1f}s tempo {float(np.atleast_1d(tempo)[0]):.1f} first beat {bt[0]:.2f}s")
    print("   energy/2s:", bars)
