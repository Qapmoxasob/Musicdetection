# Music Detection API Documentation

## Base URL

```
http://localhost:5000/api
```

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the server is running.

**Response:**
```json
{
  "status": "healthy"
}
```

---

### 2. Add Song to Database

**POST** `/songs`

Add a new song to the database by uploading an audio file.

**Request:**
- **Content-Type**: `multipart/form-data`
- **Parameters**:
  - `file` (required): Audio file (WAV, MP3, FLAC, OGG, AAC)
  - `title` (optional): Song title
  - `artist` (optional): Artist name
  - `album` (optional): Album name

**Example:**
```bash
curl -X POST -F "file=@song.mp3" \
     -F "title=Song Title" \
     -F "artist=Artist Name" \
     http://localhost:5000/api/songs
```

**Response:**
```json
{
  "message": "Song added successfully",
  "song": {
    "id": 1,
    "title": "Song Title",
    "artist": "Artist Name",
    "album": "",
    "duration": 180.5,
    "fingerprint_count": 1250,
    "created_at": "2026-07-21T10:00:00",
    "updated_at": "2026-07-21T10:00:00"
  }
}
```

**Status Codes:**
- `201`: Song created successfully
- `400`: Invalid file or missing parameters
- `500`: Server error

---

### 3. Identify Song

**POST** `/identify`

Identify a song by uploading an audio sample.

**Request:**
- **Content-Type**: `multipart/form-data`
- **Parameters**:
  - `file` (required): Audio sample file

**Example:**
```bash
curl -X POST -F "file=@sample.wav" http://localhost:5000/api/identify
```

**Response:**
```json
{
  "matches": [
    {
      "song": {
        "id": 1,
        "title": "Song Title",
        "artist": "Artist Name",
        "duration": 180.5
      },
      "confidence": 95.42,
      "matches": 345
    }
  ],
  "query_hashes_count": 450,
  "database_songs_count": 5
}
```

**Status Codes:**
- `200`: Identification successful
- `400`: Invalid file
- `500`: Server error

---

### 4. Get All Songs

**GET** `/songs`

Retrieve all songs in the database.

**Query Parameters:**
- `page` (optional): Page number (default: 1)

**Example:**
```bash
curl http://localhost:5000/api/songs?page=1
```

**Response:**
```json
{
  "songs": [
    {
      "id": 1,
      "title": "Song Title",
      "artist": "Artist Name",
      "album": "Album Name",
      "duration": 180.5,
      "fingerprint_count": 1250,
      "created_at": "2026-07-21T10:00:00",
      "updated_at": "2026-07-21T10:00:00"
    }
  ],
  "total": 1,
  "pages": 1,
  "current_page": 1
}
```

---

### 5. Get Song by ID

**GET** `/songs/<song_id>`

Retrieve details of a specific song.

**Example:**
```bash
curl http://localhost:5000/api/songs/1
```

**Response:**
```json
{
  "id": 1,
  "title": "Song Title",
  "artist": "Artist Name",
  "album": "Album Name",
  "duration": 180.5,
  "fingerprint_count": 1250,
  "created_at": "2026-07-21T10:00:00",
  "updated_at": "2026-07-21T10:00:00"
}
```

---

### 6. Delete Song

**DELETE** `/songs/<song_id>`

Delete a song from the database.

**Example:**
```bash
curl -X DELETE http://localhost:5000/api/songs/1
```

**Response:**
```json
{
  "message": "Song deleted successfully"
}
```

**Status Codes:**
- `200`: Song deleted successfully
- `404`: Song not found
- `500`: Server error

---

### 7. Database Statistics

**GET** `/stats`

Get database statistics.

**Example:**
```bash
curl http://localhost:5000/api/stats
```

**Response:**
```json
{
  "total_songs": 100,
  "total_fingerprints": 125000,
  "total_match_results": 542
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Unsupported format. Allowed: wav, mp3, flac, ogg, aac"
}
```

### 404 Not Found
```json
{
  "error": "Not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

---

## Rate Limiting

Currently no rate limiting. Implement as needed for production.

## Authentication

Currently no authentication required. Implement JWT or similar for production.

## CORS

CORS is enabled for all origins. Restrict in production:

Edit `app.py`:
```python
CORS(app, origins=['https://yourdomain.com'])
```
