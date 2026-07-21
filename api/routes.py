"""API routes for music detection"""

from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
from app import db
from models.database import Song, Fingerprint, MatchResult
from src.fingerprinting import Fingerprinter
from src.matching import Matcher
from src.audio_processor import AudioProcessor
from src.utils import allowed_file, save_uploaded_file, cleanup_file
import librosa
import numpy as np

api_bp = Blueprint('api', __name__)
fingerprinter = Fingerprinter()
matcher = Matcher()
processor = AudioProcessor()


@api_bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


@api_bp.route('/songs', methods=['GET'])
def get_songs():
    """Get all songs in database"""
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['RESULTS_PER_PAGE']
    
    pagination = Song.query.paginate(page=page, per_page=per_page)
    songs = [song.to_dict() for song in pagination.items]
    
    return jsonify({
        'songs': songs,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200


@api_bp.route('/songs/<int:song_id>', methods=['GET'])
def get_song(song_id):
    """Get song by ID"""
    song = Song.query.get_or_404(song_id)
    return jsonify(song.to_dict()), 200


@api_bp.route('/songs', methods=['POST'])
def add_song():
    """Add a new song to database"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': f'Unsupported format. Allowed: {", ".join(current_app.config["ALLOWED_EXTENSIONS"])}'}), 400
    
    # Get metadata
    title = request.form.get('title', file.filename)
    artist = request.form.get('artist', 'Unknown')
    album = request.form.get('album', '')
    
    try:
        # Save file
        file_path = save_uploaded_file(file)
        if not file_path:
            return jsonify({'error': 'Failed to save file'}), 500
        
        # Load audio
        audio_data, sr = librosa.load(file_path, sr=current_app.config['SAMPLE_RATE'], mono=True)
        duration = librosa.get_duration(y=audio_data, sr=sr)
        
        # Generate fingerprint
        hashes = fingerprinter.generate_fingerprint(file_path)
        
        # Create song entry
        import hashlib
        file_hash = hashlib.sha256(open(file_path, 'rb').read()).hexdigest()
        
        song = Song(
            title=title,
            artist=artist,
            album=album,
            duration=duration,
            file_hash=file_hash,
            fingerprint_count=len(hashes)
        )
        db.session.add(song)
        db.session.flush()  # Get the song ID
        
        # Store fingerprints
        for hash_val, time_offset in hashes:
            fingerprint = Fingerprint(
                song_id=song.id,
                hash_value=hash_val,
                time_offset=time_offset
            )
            db.session.add(fingerprint)
        
        db.session.commit()
        cleanup_file(file_path)
        
        return jsonify({
            'message': 'Song added successfully',
            'song': song.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        if 'file_path' in locals():
            cleanup_file(file_path)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/identify', methods=['POST'])
def identify_song():
    """Identify a song from audio sample"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Unsupported format'}), 400
    
    try:
        # Save query file
        file_path = save_uploaded_file(file)
        if not file_path:
            return jsonify({'error': 'Failed to save file'}), 500
        
        # Generate fingerprint for query
        query_hashes = fingerprinter.generate_fingerprint(file_path)
        
        if not query_hashes:
            cleanup_file(file_path)
            return jsonify({'error': 'Could not generate fingerprint'}), 400
        
        # Get all fingerprints from database
        fingerprints = Fingerprint.query.all()
        db_hashes = {}
        for fp in fingerprints:
            if fp.song_id not in db_hashes:
                db_hashes[fp.song_id] = []
            db_hashes[fp.song_id].append((fp.hash_value, fp.time_offset))
        
        # Match fingerprints
        matches = matcher.match_fingerprints(query_hashes, db_hashes)
        
        # Prepare response
        results = []
        for match in matches[:5]:  # Top 5 matches
            song = Song.query.get(match['song_id'])
            results.append({
                'song': song.to_dict(),
                'confidence': round(match['confidence'] * 100, 2),
                'matches': match['matches']
            })
        
        cleanup_file(file_path)
        
        return jsonify({
            'matches': results,
            'query_hashes_count': len(query_hashes),
            'database_songs_count': len(db_hashes)
        }), 200
    
    except Exception as e:
        if 'file_path' in locals():
            cleanup_file(file_path)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/songs/<int:song_id>', methods=['DELETE'])
def delete_song(song_id):
    """Delete song from database"""
    song = Song.query.get_or_404(song_id)
    
    try:
        db.session.delete(song)
        db.session.commit()
        return jsonify({'message': 'Song deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    total_songs = Song.query.count()
    total_fingerprints = Fingerprint.query.count()
    total_matches = MatchResult.query.count()
    
    return jsonify({
        'total_songs': total_songs,
        'total_fingerprints': total_fingerprints,
        'total_match_results': total_matches
    }), 200
