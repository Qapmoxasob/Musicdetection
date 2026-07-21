# Music Detection System

A Shazam-like music detection system that identifies songs from audio samples using fingerprinting and acoustic matching.

## Features

- **Audio Fingerprinting**: Generate unique fingerprints for songs
- **Database Management**: Store and manage song metadata
- **Real-time Matching**: Identify songs from audio samples
- **Spectrogram Analysis**: Advanced audio feature extraction
- **Web API**: RESTful API for song identification

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py

# Identify a song
curl -X POST -F "file=@sample.wav" http://localhost:5000/api/identify
```

## Project Structure

```
Musicdetection/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── config.py             # Configuration settings
├── database.db           # SQLite database
├── src/
│   ├── __init__.py
│   ├── fingerprinting.py # Fingerprint generation
│   ├── matching.py       # Song matching algorithms
│   ├── audio_processor.py # Audio processing utilities
│   └── utils.py          # Helper functions
├── models/
│   ├── __init__.py
│   ├── database.py       # Database models
│   └── fingerprint.py    # Fingerprint model
├── api/
│   ├── __init__.py
│   ├── routes.py         # API endpoints
│   └── schemas.py        # Request/response schemas
├── tests/
│   ├── __init__.py
│   ├── test_fingerprinting.py
│   ├── test_matching.py
│   └── test_api.py
├── data/
│   ├── sample_songs/     # Sample audio files
│   └── training/         # Training datasets
└── docs/
    ├── API.md            # API documentation
    └── SETUP.md          # Setup instructions
```

## Installation

See [SETUP.md](docs/SETUP.md) for detailed installation instructions.

## API Documentation

See [API.md](docs/API.md) for complete API reference.

## License

MIT
