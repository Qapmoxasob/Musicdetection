# Setup Instructions

## Prerequisites

- Python 3.8 or higher
- pip package manager
- FFmpeg (for audio processing)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Qapmoxasob/Musicdetection.git
cd Musicdetection
```

### 2. Create virtual environment

```bash
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

**On macOS:**
```bash
brew install ffmpeg
```

**On Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**On Windows:**
Download from [FFmpeg official site](https://ffmpeg.org/download.html)

### 5. Initialize database

```bash
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print('Database initialized')"
```

## Running the Application

### Development Server

```bash
python app.py
```

The server will start at `http://localhost:5000`

### Running Tests

```bash
pytest tests/ -v
```

With coverage:
```bash
pytest tests/ --cov=src --cov=api -v
```

## Configuration

Edit `config.py` to customize settings:

- **Audio Processing**: Sample rate, FFT size, Mel frequency bands
- **Fingerprinting**: Hash length, anchor interval, target zones
- **Matching**: Confidence threshold, minimum matches required
- **File Upload**: Maximum file size, allowed extensions

## Environment Variables

Create a `.env` file:

```bash
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_URL=sqlite:///database.db
SECRET_KEY=your-secret-key-here
```

## Database

The system uses SQLite by default. To use a different database:

1. Update `DATABASE_URL` in `.env`
2. Install the appropriate driver (e.g., `pip install psycopg2` for PostgreSQL)
3. Reinitialize the database

## Troubleshooting

### ModuleNotFoundError

Ensure virtual environment is activated and all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Audio Processing Errors

Make sure FFmpeg is installed and accessible:
```bash
ffmpeg -version
```

### Database Lock Error

Delete `database.db` and reinitialize:
```bash
rm database.db
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

## Next Steps

See [API.md](API.md) for API documentation and usage examples.
