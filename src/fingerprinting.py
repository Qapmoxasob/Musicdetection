"""Audio fingerprinting module for music detection"""

import numpy as np
from .audio_processor import AudioProcessor
from config import Config
import hashlib


class Fingerprinter:
    """Generate audio fingerprints for music identification"""
    
    def __init__(self):
        self.processor = AudioProcessor()
        self.anchor_interval = Config.ANCHOR_INTERVAL
        self.target_zone_min = Config.TARGET_ZONE_MIN
        self.target_zone_max = Config.TARGET_ZONE_MAX
        self.hash_time_delta_max = Config.HASH_TIME_DELTA_MAX
        self.peak_neighborhood = Config.PEAK_NEIGHBORHOOD_SIZE
    
    def generate_fingerprint(self, file_path):
        """Generate fingerprint from audio file"""
        # Load and preprocess audio
        audio_data, sr = self.processor.load_audio(file_path)
        audio_data = self.processor.apply_preprocessing(audio_data)
        
        # Compute spectrogram
        spectrogram = self.processor.compute_mel_spectrogram(audio_data)
        
        # Extract peaks
        peak_indices = self.processor.extract_peaks(spectrogram, self.peak_neighborhood)
        
        # Generate hashes
        hashes = self._generate_hashes(peak_indices, spectrogram.shape)
        
        return hashes
    
    def _generate_hashes(self, peaks, spectrogram_shape):
        """Generate constellation hashes from peaks (Shazam-like algorithm)"""
        hashes = []
        peaks_list = list(zip(peaks[0], peaks[1]))
        
        # For each anchor point
        for i, anchor in enumerate(peaks_list):
            anchor_freq, anchor_time = anchor
            
            # Find target points within the target zone
            for j, target in enumerate(peaks_list):
                if i == j:
                    continue
                
                target_freq, target_time = target
                
                # Calculate time delta
                time_delta = target_time - anchor_time
                if time_delta < 0 or time_delta > self.hash_time_delta_max:
                    continue
                
                # Calculate frequency difference
                freq_delta = target_freq - anchor_freq
                
                # Create hash
                hash_value = self._create_hash(anchor_freq, target_freq, time_delta)
                hashes.append((hash_value, anchor_time))
        
        return hashes
    
    def _create_hash(self, anchor_freq, target_freq, time_delta):
        """Create a hash from frequency and time information"""
        # Combine frequency and time delta into a single hash
        hash_input = f"{int(anchor_freq)}_{int(target_freq)}_{int(time_delta)}"
        hash_obj = hashlib.sha256(hash_input.encode())
        return hash_obj.hexdigest()[:16]  # Use first 16 chars
    
    def fingerprint_from_array(self, audio_array, sr=Config.SAMPLE_RATE):
        """Generate fingerprint from audio array"""
        # Preprocess
        audio_array = self.processor.apply_preprocessing(audio_array)
        
        # Compute spectrogram
        spectrogram = self.processor.compute_mel_spectrogram(audio_array)
        
        # Extract peaks
        peak_indices = self.processor.extract_peaks(spectrogram, self.peak_neighborhood)
        
        # Generate hashes
        hashes = self._generate_hashes(peak_indices, spectrogram.shape)
        
        return hashes
    
    def get_fingerprint_summary(self, hashes):
        """Get a summary hash of the fingerprint"""
        combined = ''.join([h[0] for h in hashes[:100]])  # Use first 100 hashes
        summary_hash = hashlib.sha256(combined.encode()).hexdigest()
        return summary_hash
