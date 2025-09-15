import spotipy
from spotipy.oauth2 import SpotifyClientCredentials, SpotifyOAuth
import time
import logging
from typing import List, Dict, Optional, Tuple
import pandas as pd
from src.config.config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpotifyTrackAnalyzer:
    """
    Classe para análise eficiente de tracks do Spotify com foco em energia e tonalidade
    """
    
    def __init__(self, use_user_auth: bool = False):
        """
        Inicializa o cliente Spotify
        
        Args:
            use_user_auth: Se True, usa autenticação de usuário (para playlists privadas)
                          Se False, usa client credentials (para dados públicos)
        """
        self.config = Config()
        
        if use_user_auth:
            self.sp = spotipy.Spotify(
                auth_manager=SpotifyOAuth(
                    client_id=self.config.SPOTIPY_CLIENT_ID,
                    client_secret=self.config.SPOTIPY_CLIENT_SECRET,
                    redirect_uri=self.config.SPOTIPY_REDIRECT_URI,
                    scope="user-library-read playlist-read-private"
                )
            )
        else:
            self.sp = spotipy.Spotify(
                auth_manager=SpotifyClientCredentials(
                    client_id=self.config.SPOTIPY_CLIENT_ID,
                    client_secret=self.config.SPOTIPY_CLIENT_SECRET
                )
            )
    
    def search_tracks_by_energy_and_key(
        self, 
        query: str, 
        energy_min: float = 0.0, 
        energy_max: float = 1.0,
        key: Optional[int] = None,
        mode: Optional[int] = None,
        limit: int = 50,
        market: str = 'BR'
    ) -> List[Dict]:
        """
        Busca tracks com filtros específicos de energia e tonalidade
        
        Args:
            query: Termo de busca
            energy_min: Energia mínima (0.0 - 1.0)
            energy_max: Energia máxima (0.0 - 1.0)
            key: Tonalidade (0-11, onde 0=C, 1=C#, etc.)
            mode: Modo (0=menor, 1=maior)
            limit: Número máximo de resultados
            market: Mercado para busca
            
        Returns:
            Lista de tracks com informações de áudio
        """
        try:
            # Busca inicial
            results = self.sp.search(
                q=query,
                type='track',
                limit=min(limit, 50),  # Spotify limita a 50 por request
                market=market
            )
            
            tracks = results['tracks']['items']
            if not tracks:
                return []
            
            # Obtém IDs dos tracks
            track_ids = [track['id'] for track in tracks]
            
            # Busca features de áudio em lote
            audio_features = self.sp.audio_features(track_ids)
            
            # Filtra tracks baseado nos critérios
            filtered_tracks = []
            for track, features in zip(tracks, audio_features):
                if not features:
                    continue
                    
                # Aplica filtros
                if not (energy_min <= features['energy'] <= energy_max):
                    continue
                    
                if key is not None and features['key'] != key:
                    continue
                    
                if mode is not None and features['mode'] != mode:
                    continue
                
                # Adiciona informações de áudio ao track
                track['audio_features'] = features
                filtered_tracks.append(track)
            
            return filtered_tracks
            
        except Exception as e:
            logger.error(f"Erro na busca: {e}")
            return []
    
    def get_track_audio_features(self, track_ids: List[str]) -> Dict[str, Dict]:
        """
        Obtém features de áudio para múltiplos tracks
        
        Args:
            track_ids: Lista de IDs dos tracks
            
        Returns:
            Dicionário com features por track ID
        """
        try:
            # Processa em lotes de 100 (limite da API)
            batch_size = 100
            all_features = {}
            
            for i in range(0, len(track_ids), batch_size):
                batch = track_ids[i:i + batch_size]
                features = self.sp.audio_features(batch)
                
                for track_id, feature in zip(batch, features):
                    if feature:
                        all_features[track_id] = feature
                
                # Rate limiting
                time.sleep(self.config.RATE_LIMIT_DELAY)
            
            return all_features
            
        except Exception as e:
            logger.error(f"Erro ao obter features: {e}")
            return {}
    
    def analyze_playlist_by_energy(
        self, 
        playlist_id: str, 
        energy_ranges: List[Tuple[float, float]],
        key_preferences: Optional[List[int]] = None
    ) -> Dict:
        """
        Analisa uma playlist e categoriza tracks por energia
        
        Args:
            playlist_id: ID da playlist
            energy_ranges: Lista de tuplas (min, max) para categorias de energia
            key_preferences: Lista de tonalidades preferidas
            
        Returns:
            Dicionário com tracks categorizados
        """
        try:
            # Obtém tracks da playlist
            results = self.sp.playlist_tracks(playlist_id)
            tracks = results['items']
            
            # Processa todas as páginas
            while results['next']:
                results = self.sp.next(results)
                tracks.extend(results['items'])
            
            # Extrai IDs dos tracks
            track_ids = []
            track_info = {}
            
            for item in tracks:
                if item['track'] and item['track']['id']:
                    track_id = item['track']['id']
                    track_ids.append(track_id)
                    track_info[track_id] = {
                        'name': item['track']['name'],
                        'artists': [artist['name'] for artist in item['track']['artists']],
                        'album': item['track']['album']['name']
                    }
            
            # Obtém features de áudio
            audio_features = self.get_track_audio_features(track_ids)
            
            # Categoriza por energia
            categorized = {}
            for i, (min_energy, max_energy) in enumerate(energy_ranges):
                category_name = f"Energia {min_energy:.1f}-{max_energy:.1f}"
                categorized[category_name] = []
                
                for track_id, features in audio_features.items():
                    if min_energy <= features['energy'] <= max_energy:
                        # Filtra por tonalidade se especificado
                        if key_preferences and features['key'] not in key_preferences:
                            continue
                            
                        track_data = track_info[track_id].copy()
                        track_data['audio_features'] = features
                        categorized[category_name].append(track_data)
            
            return categorized
            
        except Exception as e:
            logger.error(f"Erro ao analisar playlist: {e}")
            return {}
    
    def get_energy_distribution(self, track_ids: List[str]) -> pd.DataFrame:
        """
        Analisa distribuição de energia de uma lista de tracks
        
        Args:
            track_ids: Lista de IDs dos tracks
            
        Returns:
            DataFrame com estatísticas de energia
        """
        audio_features = self.get_track_audio_features(track_ids)
        
        if not audio_features:
            return pd.DataFrame()
        
        # Converte para DataFrame
        features_data = []
        for track_id, features in audio_features.items():
            features_data.append({
                'track_id': track_id,
                'energy': features['energy'],
                'valence': features['valence'],
                'danceability': features['danceability'],
                'key': features['key'],
                'mode': features['mode'],
                'tempo': features['tempo']
            })
        
        df = pd.DataFrame(features_data)
        
        # Adiciona categorias de energia
        df['energy_category'] = pd.cut(
            df['energy'], 
            bins=[0, 0.3, 0.6, 0.8, 1.0], 
            labels=['Baixa', 'Média', 'Alta', 'Muito Alta']
        )
        
        return df
    
    def find_similar_energy_tracks(
        self, 
        reference_track_id: str, 
        target_energy: float, 
        tolerance: float = 0.1,
        limit: int = 20
    ) -> List[Dict]:
        """
        Encontra tracks com energia similar a uma track de referência
        
        Args:
            reference_track_id: ID da track de referência
            target_energy: Energia alvo
            tolerance: Tolerância para energia
            limit: Número máximo de resultados
            
        Returns:
            Lista de tracks similares
        """
        try:
            # Obtém features da track de referência
            ref_features = self.sp.audio_features([reference_track_id])[0]
            if not ref_features:
                return []
            
            # Busca tracks similares usando recommendations
            recommendations = self.sp.recommendations(
                seed_tracks=[reference_track_id],
                target_energy=target_energy,
                limit=limit
            )
            
            # Filtra por tolerância de energia
            similar_tracks = []
            for track in recommendations['tracks']:
                track_features = self.sp.audio_features([track['id']])[0]
                if track_features:
                    energy_diff = abs(track_features['energy'] - target_energy)
                    if energy_diff <= tolerance:
                        track['audio_features'] = track_features
                        track['energy_difference'] = energy_diff
                        similar_tracks.append(track)
            
            # Ordena por diferença de energia
            similar_tracks.sort(key=lambda x: x['energy_difference'])
            
            return similar_tracks
            
        except Exception as e:
            logger.error(f"Erro ao encontrar tracks similares: {e}")
            return []
