"""Audio processing utilities for music detection"""

import numpy as np
from scipy import signal
from scipy.io import wavfile
import librosa
import librosa.feature
from pydub import AudioSegment
import os
from config import Config


class AudioProcessor:
    """Handles audio file processing and feature extraction"""
    
    def __init__(self, sample_rate=Config.SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.n_fft = Config.N_FFT
        self.n_mels = Config.N_MELS
        self.hop_length = Config.HOP_LENGTH
    
    def load_audio(self, file_path):
        """Load audio file and convert to mono"""
        # Support multiple formats
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.wav':
            y, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
        elif ext in ['.mp3', '.flac', '.ogg', '.aac']:
            y, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
        else:
            raise ValueError(f'Unsupported audio format: {ext}')
        
        return y, sr
    
    def compute_spectrogram(self, audio_data):
        """Compute STFT spectrogram"""
        D = librosa.stft(audio_data, n_fft=self.n_fft, hop_length=self.hop_length)
        S = np.abs(D)
        S_db = librosa.power_to_db(S**2, ref=np.max)
        return S_db
    
    def compute_mel_spectrogram(self, audio_data):
        """Compute mel-scale spectrogram"""
        S = librosa.feature.melspectrogram(
            y=audio_data,
            sr=self.sample_rate,
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            n_mels=self.n_mels
        )
        S_db = librosa.power_to_db(S, ref=np.max)
        return S_db
    
    def extract_peaks(self, spectrogram, neighborhood_size=10):
        """Extract local maxima peaks from spectrogram"""
        # Use scipy's peak detection
        peaks = np.zeros_like(spectrogram, dtype=bool)
        
        for i in range(1, spectrogram.shape[0] - 1):
            for j in range(1, spectrogram.shape[1] - 1):
                # Define local neighborhood
                neighborhood = spectrogram[
                    max(0, i-neighborhood_size):min(spectrogram.shape[0], i+neighborhood_size+1),
                    max(0, j-neighborhood_size):min(spectrogram.shape[1], j+neighborhood_size+1)
                ]
                
                if spectrogram[i, j] == np.max(neighborhood):
                    peaks[i, j] = True
        
        peak_indices = np.where(peaks)
        return peak_indices
    
    def normalize_audio(self, audio_data):
        """Normalize audio to [-1, 1] range"""
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            return audio_data / max_val
        return audio_data
    
    def apply_preprocessing(self, audio_data):
        """Apply preprocessing to audio"""
        # Normalize
        audio_data = self.normalize_audio(audio_data)
        
        # High-pass filter to remove low-frequency noise
        sos = signal.butter(5, 100, 'hp', fs=self.sample_rate, output='sos')
        audio_data = signal.sosfilt(sos, audio_data)
        
        return audio_data
    
    def extract_mfcc(self, audio_data, n_mfcc=13):
        """Extract MFCC features"""
        mfcc = librosa.feature.mfcc(
            y=audio_data,
            sr=self.sample_rate,
            n_mfcc=n_mfcc,
            n_fft=self.n_fft,
            hop_length=self.hop_length
        )
        return mfcc
    
    def extract_chroma(self, audio_data):
        """Extract chroma features"""
        chroma = librosa.feature.chroma_stft(
            y=audio_data,
            sr=self.sample_rate,
            n_fft=self.n_fft,
            hop_length=self.hop_length
        )
        return chroma
    
    def trim_silence(self, audio_data, threshold_db=-40):
        """Trim silence from beginning and end"""
        trimmed, _ = librosa.effects.trim(audio_data, top_db=-threshold_db)
        return trimmed
