"""Song matching algorithms for music identification"""

import numpy as np
from collections import defaultdict
from config import Config


class Matcher:
    """Match audio fingerprints to database entries"""
    
    def __init__(self):
        self.confidence_threshold = Config.CONFIDENCE_THRESHOLD
        self.min_matches = Config.MIN_MATCHES
        self.match_window = Config.MATCH_WINDOW
    
    def match_fingerprints(self, query_hashes, database_hashes):
        """
        Match query fingerprint against database entries
        
        Args:
            query_hashes: List of (hash, time) tuples from query
            database_hashes: Dict of {song_id: [(hash, time), ...]}
        
        Returns:
            List of matches sorted by confidence
        """
        matches = defaultdict(lambda: {'matches': 0, 'time_offsets': []})
        
        # Create hash lookup for database
        hash_to_songs = defaultdict(list)
        for song_id, hashes in database_hashes.items():
            for hash_val, time_val in hashes:
                hash_to_songs[hash_val].append((song_id, time_val))
        
        # Match query hashes
        for query_hash, query_time in query_hashes:
            if query_hash in hash_to_songs:
                for song_id, db_time in hash_to_songs[query_hash]:
                    time_offset = db_time - query_time
                    matches[song_id]['matches'] += 1
                    matches[song_id]['time_offsets'].append(time_offset)
        
        # Filter and score matches
        results = []
        for song_id, match_data in matches.items():
            match_count = match_data['matches']
            
            if match_count >= self.min_matches:
                # Calculate confidence based on match count and consistency
                confidence = self._calculate_confidence(
                    match_count,
                    len(query_hashes),
                    match_data['time_offsets']
                )
                
                if confidence >= self.confidence_threshold:
                    results.append({
                        'song_id': song_id,
                        'matches': match_count,
                        'confidence': confidence,
                        'time_offset': np.median(match_data['time_offsets'])
                    })
        
        # Sort by confidence
        results.sort(key=lambda x: x['confidence'], reverse=True)
        return results
    
    def _calculate_confidence(self, match_count, query_length, time_offsets):
        """Calculate confidence score for a match"""
        # Base confidence from match ratio
        base_confidence = match_count / max(query_length, 1)
        
        # Adjust based on time offset consistency
        if time_offsets:
            time_variance = np.var(time_offsets)
            time_consistency = 1.0 / (1.0 + time_variance / 1000.0)
        else:
            time_consistency = 0.5
        
        # Combined confidence
        confidence = (base_confidence * 0.7) + (time_consistency * 0.3)
        return min(confidence, 1.0)
    
    def cluster_matches(self, query_hashes, matches_per_song):
        """
        Cluster time offsets to find consistent matches
        
        Args:
            query_hashes: List of (hash, time) tuples
            matches_per_song: Dict of {song_id: [(hash, time), ...]}
        
        Returns:
            Clustered matches with dominant time offsets
        """
        clustered = defaultdict(lambda: {'clusters': [], 'sizes': []})
        
        for song_id, offsets in matches_per_song.items():
            if len(offsets) == 0:
                continue
            
            # Simple clustering of time offsets
            sorted_offsets = sorted(offsets)
            clusters = []
            current_cluster = [sorted_offsets[0]]
            
            for offset in sorted_offsets[1:]:
                if offset - current_cluster[-1] <= self.match_window:
                    current_cluster.append(offset)
                else:
                    clusters.append(current_cluster)
                    current_cluster = [offset]
            
            if current_cluster:
                clusters.append(current_cluster)
            
            # Store clusters sorted by size
            cluster_sizes = [(len(c), np.median(c)) for c in clusters]
            cluster_sizes.sort(reverse=True)
            
            clustered[song_id]['clusters'] = clusters
            clustered[song_id]['sizes'] = cluster_sizes
        
        return clustered
