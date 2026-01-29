import numpy as np
import soundfile as sf
import os

def generate_tone(filename, freq=440, duration=2.0, sr=22050, stereo=True, phase_shift=0):
    t = np.linspace(0, duration, int(sr * duration))
    # Left channel
    L = 0.5 * np.sin(2 * np.pi * freq * t)
    # Right channel (with optional phase shift)
    R = 0.5 * np.sin(2 * np.pi * freq * t + phase_shift)
    
    if stereo:
        audio = np.stack([L, R], axis=1)
    else:
        audio = L
        
    sf.write(filename, audio, sr)

def generate_white_noise(filename, duration=2.0, sr=22050):
    noise = np.random.normal(0, 0.1, (int(sr * duration), 2))
    sf.write(filename, noise, sr)

def main():
    os.makedirs("test_audio", exist_ok=True)
    
    # 1. Mono-ish file (perfect correlation)
    generate_tone("test_audio/mono_sine.wav", phase_shift=0)
    
    # 2. Wide file (phase shifted)
    generate_tone("test_audio/wide_sine.wav", phase_shift=np.pi/2)
    
    # 3. Noise (should be essentially full dynamic range usage in terms of randomness, but constant RMS)
    generate_white_noise("test_audio/noise.wav")
    
    print("Generated test files in test_audio/")

if __name__ == "__main__":
    main()
