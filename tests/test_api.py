"""Tests for API endpoints"""

import unittest
import json
from app import create_app, db
from models.database import Song


class TestAPI(unittest.TestCase):
    """Test API endpoints"""
    
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
    
    def test_get_songs_empty(self):
        """Test get songs when database is empty"""
        response = self.client.get('/api/songs')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['songs']), 0)
    
    def test_stats(self):
        """Test statistics endpoint"""
        response = self.client.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('total_songs', data)
        self.assertIn('total_fingerprints', data)


if __name__ == '__main__':
    unittest.main()
