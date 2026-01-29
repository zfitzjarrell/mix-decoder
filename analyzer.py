import librosa
import numpy as np
import scipy.stats

def load_audio(file_path, sr=22050):
    """
    Load an audio file.
    Returns:
        y: audio time series
        sr: sampling rate
    """
    try:
        y, sr = librosa.load(file_path, sr=sr, mono=False)
        return y, sr
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None, None

def analyze_width(y):
    """
    Analyze stereo width using channel correlation.
    Returns a score between 0.0 (mono) and 1.0 (wide).
    """
    if y.ndim < 2:
        return 0.0
    
    # 1 - Correlation between L and R
    # np.corrcoef returns matrix [[1, corr], [corr, 1]]
    try:
        correlation = np.corrcoef(y[0], y[1])[0, 1]
        width = 1.0 - correlation
        return max(0.0, min(1.0, width)) # Clamp between 0 and 1
    except:
        return 0.0

def analyze_depth(y):
    """
    Analyze depth using Dynamic Range and Spectral Flatness.
    Returns a dictionary with raw metrics.
    """
    # Convert to mono for spectral analysis
    y_mono = librosa.to_mono(y)
    
    # Dynamic Range (Crest Factor)
    rms = np.sqrt(np.mean(y_mono**2))
    peak = np.max(np.abs(y_mono))
    dynamic_range = 20 * np.log10(peak / (rms + 1e-6))
    
    # Spectral Flatness
    flatness = np.mean(librosa.feature.spectral_flatness(y=y_mono))
    
    return {
        "dynamic_range_db": dynamic_range,
        "spectral_flatness": flatness
    }

def analyze_clarity_mud(y, sr):
    """
    Analyze Clarity vs Mud.
    Returns Spectral Centroid and 200-500Hz Energy Ratio.
    """
    y_mono = librosa.to_mono(y)
    
    # Spectral Centroid
    centroid = np.mean(librosa.feature.spectral_centroid(y=y_mono, sr=sr))
    
    # 200-500Hz Energy Ratio
    S = np.abs(librosa.stft(y_mono))
    freqs = librosa.fft_frequencies(sr=sr)
    
    # Indices for 200-500Hz
    low_idx = np.searchsorted(freqs, 200)
    high_idx = np.searchsorted(freqs, 500)
    
    total_energy = np.sum(S)
    mud_energy = np.sum(S[low_idx:high_idx, :])
    
    mud_ratio = mud_energy / (total_energy + 1e-6)
    
    return {
        "spectral_centroid_hz": centroid,
        "mud_energy_ratio": mud_ratio
    }

def analyze_punch_groove(y, sr):
    """
    Analyze Punch (Onset Strength) and Groove (Tempogram/Beat Confidence).
    """
    y_mono = librosa.to_mono(y)
    
    # Punch: Onset Strength Mean
    onset_env = librosa.onset.onset_strength(y=y_mono, sr=sr)
    punch_score = np.mean(onset_env)
    
    # Groove: Tempogram variability (simple proxy for now)
    # A strong beat has consistent tempogram
    tempogram = librosa.feature.tempogram(onset_envelope=onset_env, sr=sr)
    groove_score = np.mean(tempogram)
    
    return {
        "punch_score": punch_score,
        "groove_score": groove_score
    }

def analyze_warmth_character(y, sr):
    """
    Analyze Warmth (Spectral Rolloff) and Character (MFCCs).
    """
    y_mono = librosa.to_mono(y)
    
    # Spectral Rolloff (85%)
    rolloff = np.mean(librosa.feature.spectral_rolloff(y=y_mono, sr=sr, roll_percent=0.85))
    
    # MFCCs (just taking means of first few coeffs for 'character' fingerprint)
    mfcc = librosa.feature.mfcc(y=y_mono, sr=sr, n_mfcc=13)
    mfcc_means = np.mean(mfcc, axis=1).tolist()
    
    return {
        "spectral_rolloff_hz": rolloff,
        "mfcc_means": mfcc_means
    }
