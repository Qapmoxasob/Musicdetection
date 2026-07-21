"""Database models for music detection system"""

from app import db
from datetime import datetime
import json


class Song(db.Model):
    """Song model"""
    __tablename__ = 'songs'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    artist = db.Column(db.String(255), nullable=False)
    album = db.Column(db.String(255))
    duration = db.Column(db.Float)  # in seconds
    file_hash = db.Column(db.String(64), unique=True, nullable=False)
    fingerprint_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    fingerprints = db.relationship('Fingerprint', backref='song', lazy=True, cascade='all, delete-orphan')
    match_results = db.relationship('MatchResult', backref='song', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'album': self.album,
            'duration': self.duration,
            'fingerprint_count': self.fingerprint_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Song {self.title} by {self.artist}>'


class Fingerprint(db.Model):
    """Fingerprint model"""
    __tablename__ = 'fingerprints'
    
    id = db.Column(db.Integer, primary_key=True)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False, index=True)
    hash_value = db.Column(db.String(32), nullable=False, index=True)
    time_offset = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'song_id': self.song_id,
            'hash_value': self.hash_value,
            'time_offset': self.time_offset,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Fingerprint {self.hash_value} @{self.time_offset}s>'


class MatchResult(db.Model):
    """Match result model for storing identification results"""
    __tablename__ = 'match_results'
    
    id = db.Column(db.Integer, primary_key=True)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False, index=True)
    query_fingerprint = db.Column(db.Text, nullable=False)  # JSON
    matches_count = db.Column(db.Integer, default=0)
    confidence = db.Column(db.Float, default=0.0)
    time_offset = db.Column(db.Float)
    query_metadata = db.Column(db.Text)  # JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'song_id': self.song_id,
            'song': self.song.to_dict(),
            'matches_count': self.matches_count,
            'confidence': self.confidence,
            'time_offset': self.time_offset,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<MatchResult song_id={self.song_id} confidence={self.confidence}>'
