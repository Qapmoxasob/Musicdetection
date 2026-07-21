import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    
    # Audio processing settings
    SAMPLE_RATE = 44100
    CHUNK_SIZE = 4096
    HOP_LENGTH = 64
    N_FFT = 2048
    N_MELS = 128
    FREQ_SCALE = 'log'
    
    # Fingerprint settings
    FINGERPRINT_LENGTH = 32
    ANCHOR_INTERVAL = 32
    TARGET_ZONE_MIN = 0
    TARGET_ZONE_MAX = 200
    HASH_TIME_DELTA_MAX = 200
    PEAK_NEIGHBORHOOD_SIZE = 10
    MIN_HASH_TIME_DELTA = 0
    
    # Matching settings
    CONFIDENCE_THRESHOLD = 0.8
    MIN_MATCHES = 15
    MATCH_WINDOW = 5000
    
    # File upload settings
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'wav', 'mp3', 'flac', 'ogg', 'aac'}
    
    # API settings
    JSON_DATETIME_FORMAT = 'iso'
    RESULTS_PER_PAGE = 20

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
