"""Tests for matching module"""

import unittest
import numpy as np
from src.matching import Matcher


class TestMatching(unittest.TestCase):
    """Test matching functionality"""
    
    def setUp(self):
        self.matcher = Matcher()
    
    def test_matcher_initialization(self):
        """Test matcher can be initialized"""
        self.assertIsNotNone(self.matcher)
        self.assertTrue(hasattr(self.matcher, 'match_fingerprints'))
    
    def test_match_fingerprints(self):
        """Test fingerprint matching"""
        # Create sample query and database hashes
        query_hashes = [
            ('abc123', 1.0),
            ('def456', 2.0),
            ('ghi789', 3.0),
        ]
        
        database_hashes = {
            1: [
                ('abc123', 1.0),
                ('def456', 2.0),
                ('jkl012', 4.0),
            ],
            2: [
                ('mno345', 0.5),
                ('pqr678', 1.5),
            ]
        }
        
        matches = self.matcher.match_fingerprints(query_hashes, database_hashes)
        
        # Should find matches
        self.assertGreater(len(matches), 0)
    
    def test_confidence_calculation(self):
        """Test confidence score calculation"""
        # Test with perfect match
        conf1 = self.matcher._calculate_confidence(10, 10, [0, 0, 0])
        self.assertGreater(conf1, 0.8)
        
        # Test with partial match
        conf2 = self.matcher._calculate_confidence(5, 10, [10, 11, 12])
        self.assertLess(conf2, 1.0)
        self.assertGreater(conf2, 0.0)


if __name__ == '__main__':
    unittest.main()
