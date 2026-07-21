"""Tests for fingerprinting module"""

import unittest
import numpy as np
from src.fingerprinting import Fingerprinter
from src.audio_processor import AudioProcessor


class TestFingerprinting(unittest.TestCase):
    """Test fingerprinting functionality"""
    
    def setUp(self):
        self.fingerprinter = Fingerprinter()
        self.processor = AudioProcessor()
    
    def test_fingerprinter_initialization(self):
        """Test fingerprinter can be initialized"""
        self.assertIsNotNone(self.fingerprinter)
        self.assertTrue(hasattr(self.fingerprinter, 'generate_fingerprint'))
    
    def test_create_hash(self):
        """Test hash creation"""
        hash1 = self.fingerprinter._create_hash(100, 150, 50)
        hash2 = self.fingerprinter._create_hash(100, 150, 50)
        
        # Same inputs should produce same hash
        self.assertEqual(hash1, hash2)
        
        # Different inputs should produce different hashes
        hash3 = self.fingerprinter._create_hash(100, 151, 50)
        self.assertNotEqual(hash1, hash3)
    
    def test_fingerprint_from_array(self):
        """Test fingerprinting from audio array"""
        # Create synthetic audio
        duration = 2  # seconds
        sr = 44100
        freq = 440  # A4
        t = np.linspace(0, duration, int(sr * duration))
        audio = np.sin(2 * np.pi * freq * t).astype(np.float32)
        
        hashes = self.fingerprinter.fingerprint_from_array(audio, sr)
        
        # Should generate some hashes
        self.assertGreater(len(hashes), 0)
        
        # Each hash should be a tuple of (hash_value, time_offset)
        for h in hashes:
            self.assertIsInstance(h, tuple)
            self.assertEqual(len(h), 2)


if __name__ == '__main__':
    unittest.main()
