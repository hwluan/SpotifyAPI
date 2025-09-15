import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple, Any
import logging
from src.services.spotify_client import SpotifyTrackAnalyzer
from src.search.batch_processor import BatchProcessor
from src.services.cache_manager import CacheManager

logger = logging.getLogger(__name__)

class AdvancedSearchEngine:
    """
    Motor de busca avançado para tracks do Spotify com foco em energia e tonalidade
    """
    
    def __init__(self):
        self.spotify_analyzer = SpotifyTrackAnalyzer()
        self.batch_processor = BatchProcessor()
        self.cache_manager = CacheManager()
        
        # Mapeamento de tonalidades
        self.key_names = {
            0: 'C', 1: 'C#', 2: 'D', 3: 'D#', 4: 'E', 5: 'F',
            6: 'F#', 7: 'G', 8: 'G#', 9: 'A', 10: 'A#', 11: 'B'
        }
        
        # Mapeamento de modos
        self.mode_names = {0: 'Menor', 1: 'Maior'}
    
    def smart_energy_search(
        self, 
        query: str,
        target_energy: float,
        energy_tolerance: float = 0.1,
        key_preferences: Optional[List[int]] = None,
        mode_preferences: Optional[List[int]] = None,
        additional_filters: Optional[Dict] = None,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """
        Busca inteligente baseada em energia com filtros avançados
        
        Args:
            query: Termo de busca
            target_energy: Energia alvo (0.0-1.0)
            energy_tolerance: Tolerância para energia
            key_preferences: Lista de tonalidades preferidas
            mode_preferences: Lista de modos preferidos
            additional_filters: Filtros adicionais (danceability, valence, etc.)
            max_results: Número máximo de resultados
            
        Returns:
            Dicionário com resultados e estatísticas
        """
        try:
            # Define faixas de energia para busca paralela
            energy_ranges = self._create_energy_ranges(target_energy, energy_tolerance)
            
            # Busca paralela por faixas de energia
            search_results = self.batch_processor.parallel_search_by_energy_ranges(
                query=query,
                energy_ranges=energy_ranges,
                key_preferences=key_preferences,
                tracks_per_range=max_results // len(energy_ranges)
            )
            
            # Combina e filtra resultados
            all_tracks = []
            for range_name, tracks in search_results.items():
                all_tracks.extend(tracks)
            
            # Remove duplicatas
            unique_tracks = self._remove_duplicates(all_tracks)
            
            # Aplica filtros adicionais
            filtered_tracks = self._apply_additional_filters(
                unique_tracks, additional_filters, mode_preferences
            )
            
            # Ordena por proximidade da energia alvo
            sorted_tracks = self._sort_by_energy_proximity(filtered_tracks, target_energy)
            
            # Limita resultados
            final_tracks = sorted_tracks[:max_results]
            
            # Gera estatísticas
            stats = self._generate_search_stats(final_tracks, target_energy)
            
            return {
                'tracks': final_tracks,
                'statistics': stats,
                'search_params': {
                    'query': query,
                    'target_energy': target_energy,
                    'energy_tolerance': energy_tolerance,
                    'key_preferences': key_preferences,
                    'mode_preferences': mode_preferences
                }
            }
            
        except Exception as e:
            logger.error(f"Erro na busca inteligente: {e}")
            return {'tracks': [], 'statistics': {}, 'error': str(e)}
    
    def _create_energy_ranges(self, target_energy: float, tolerance: float) -> List[Tuple[float, float]]:
        """Cria faixas de energia para busca paralela"""
        ranges = []
        
        # Faixa principal (mais específica)
        main_min = max(0.0, target_energy - tolerance)
        main_max = min(1.0, target_energy + tolerance)
        ranges.append((main_min, main_max))
        
        # Faixas adjacentes (menos específicas)
        if target_energy > tolerance:
            ranges.append((max(0.0, target_energy - tolerance * 2), main_min))
        
        if target_energy < 1.0 - tolerance:
            ranges.append((main_max, min(1.0, target_energy + tolerance * 2)))
        
        return ranges
    
    def _remove_duplicates(self, tracks: List[Dict]) -> List[Dict]:
        """Remove tracks duplicadas baseado no ID"""
        seen_ids = set()
        unique_tracks = []
        
        for track in tracks:
            if track['id'] not in seen_ids:
                seen_ids.add(track['id'])
                unique_tracks.append(track)
        
        return unique_tracks
    
    def _apply_additional_filters(
        self, 
        tracks: List[Dict], 
        additional_filters: Optional[Dict],
        mode_preferences: Optional[List[int]]
    ) -> List[Dict]:
        """Aplica filtros adicionais aos tracks"""
        if not additional_filters and not mode_preferences:
            return tracks
        
        filtered_tracks = []
        
        for track in tracks:
            features = track.get('audio_features', {})
            if not features:
                continue
            
            # Filtra por modo
            if mode_preferences and features.get('mode') not in mode_preferences:
                continue
            
            # Aplica filtros adicionais (ex.: tempo/BPM, danceability, valence, etc.)
            if additional_filters:
                passes_filters = True
                for feature_name, (min_val, max_val) in additional_filters.items():
                    if feature_name in features:
                        value = features[feature_name]
                        if not (min_val <= value <= max_val):
                            passes_filters = False
                            break
                
                if not passes_filters:
                    continue
            
            filtered_tracks.append(track)
        
        return filtered_tracks
    
    def _sort_by_energy_proximity(self, tracks: List[Dict], target_energy: float) -> List[Dict]:
        """Ordena tracks por proximidade da energia alvo"""
        for track in tracks:
            if 'audio_features' in track:
                energy = track['audio_features']['energy']
                track['energy_distance'] = abs(energy - target_energy)
        
        return sorted(tracks, key=lambda x: x.get('energy_distance', 1.0))
    
    def _generate_search_stats(self, tracks: List[Dict], target_energy: float) -> Dict:
        """Gera estatísticas da busca"""
        if not tracks:
            return {}
        
        energies = [t['audio_features']['energy'] for t in tracks if 'audio_features' in t]
        keys = [t['audio_features']['key'] for t in tracks if 'audio_features' in t]
        modes = [t['audio_features']['mode'] for t in tracks if 'audio_features' in t]
        
        # Estatísticas de energia
        energy_stats = {
            'avg_energy': np.mean(energies),
            'min_energy': np.min(energies),
            'max_energy': np.max(energies),
            'std_energy': np.std(energies),
            'target_energy': target_energy,
            'avg_distance_from_target': np.mean([abs(e - target_energy) for e in energies])
        }
        
        # Distribuição de tonalidades
        key_distribution = {}
        for key in keys:
            key_name = self.key_names.get(key, f'Key_{key}')
            key_distribution[key_name] = key_distribution.get(key_name, 0) + 1
        
        # Distribuição de modos
        mode_distribution = {}
        for mode in modes:
            mode_name = self.mode_names.get(mode, f'Mode_{mode}')
            mode_distribution[mode_name] = mode_distribution.get(mode_name, 0) + 1
        
        return {
            'total_tracks': len(tracks),
            'energy_statistics': energy_stats,
            'key_distribution': key_distribution,
            'mode_distribution': mode_distribution
        }
    
    def find_energy_matches(
        self, 
        reference_tracks: List[str],
        target_energy: float,
        tolerance: float = 0.05,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Encontra tracks com energia similar a tracks de referência
        
        Args:
            reference_tracks: Lista de IDs de tracks de referência
            target_energy: Energia alvo
            tolerance: Tolerância para energia
            max_results: Número máximo de resultados
            
        Returns:
            Lista de tracks similares
        """
        try:
            all_similar_tracks = []
            
            for ref_track_id in reference_tracks:
                similar_tracks = self.spotify_analyzer.find_similar_energy_tracks(
                    reference_track_id=ref_track_id,
                    target_energy=target_energy,
                    tolerance=tolerance,
                    limit=max_results // len(reference_tracks)
                )
                all_similar_tracks.extend(similar_tracks)
            
            # Remove duplicatas e ordena
            unique_tracks = self._remove_duplicates(all_similar_tracks)
            sorted_tracks = self._sort_by_energy_proximity(unique_tracks, target_energy)
            
            return sorted_tracks[:max_results]
            
        except Exception as e:
            logger.error(f"Erro ao encontrar matches de energia: {e}")
            return []
    
    def analyze_energy_patterns(
        self, 
        track_ids: List[str],
        time_bins: int = 4
    ) -> Dict[str, Any]:
        """
        Analisa padrões de energia em uma coleção de tracks
        
        Args:
            track_ids: Lista de IDs dos tracks
            time_bins: Número de bins temporais para análise
            
        Returns:
            Análise de padrões de energia
        """
        try:
            # Obtém features em lotes
            all_features = {}
            batches = [track_ids[i:i + 100] for i in range(0, len(track_ids), 100)]
            
            for batch in batches:
                features = self.spotify_analyzer.get_track_audio_features(batch)
                all_features.update(features)
            
            if not all_features:
                return {}
            
            # Cria DataFrame para análise
            df_data = []
            for track_id, features in all_features.items():
                if features:
                    df_data.append({
                        'track_id': track_id,
                        'energy': features['energy'],
                        'valence': features['valence'],
                        'danceability': features['danceability'],
                        'tempo': features['tempo'],
                        'key': features['key'],
                        'mode': features['mode']
                    })
            
            df = pd.DataFrame(df_data)
            
            # Análise de distribuição de energia
            energy_analysis = {
                'mean': df['energy'].mean(),
                'std': df['energy'].std(),
                'min': df['energy'].min(),
                'max': df['energy'].max(),
                'median': df['energy'].median(),
                'quartiles': df['energy'].quantile([0.25, 0.5, 0.75]).to_dict()
            }
            
            # Categorização por energia
            df['energy_category'] = pd.cut(
                df['energy'], 
                bins=[0, 0.3, 0.6, 0.8, 1.0], 
                labels=['Baixa', 'Média', 'Alta', 'Muito Alta']
            )
            
            category_distribution = df['energy_category'].value_counts().to_dict()
            
            # Correlações
            correlations = df[['energy', 'valence', 'danceability', 'tempo']].corr().to_dict()
            
            # Análise por tonalidade
            key_energy_analysis = df.groupby('key')['energy'].agg(['mean', 'count']).to_dict()
            
            return {
                'total_tracks': len(df),
                'energy_statistics': energy_analysis,
                'category_distribution': category_distribution,
                'correlations': correlations,
                'key_energy_analysis': key_energy_analysis,
                'dataframe': df
            }
            
        except Exception as e:
            logger.error(f"Erro na análise de padrões: {e}")
            return {}
    
    def recommend_energy_playlist(
        self, 
        seed_tracks: List[str],
        target_energy: float,
        energy_variance: float = 0.1,
        playlist_length: int = 20
    ) -> List[Dict]:
        """
        Recomenda playlist baseada em energia alvo
        
        Args:
            seed_tracks: Tracks de referência
            target_energy: Energia alvo
            energy_variance: Variação permitida na energia
            playlist_length: Tamanho da playlist
            
        Returns:
            Lista de tracks recomendados
        """
        try:
            # Obtém features das tracks de referência
            seed_features = self.spotify_analyzer.get_track_audio_features(seed_tracks)
            
            if not seed_features:
                return []
            
            # Calcula energia média das seeds
            seed_energies = [f['energy'] for f in seed_features.values() if f]
            avg_seed_energy = np.mean(seed_energies)
            
            # Usa energia alvo ou média das seeds
            final_target_energy = target_energy if target_energy is not None else avg_seed_energy
            
            # Busca tracks similares
            similar_tracks = self.find_energy_matches(
                reference_tracks=seed_tracks,
                target_energy=final_target_energy,
                tolerance=energy_variance,
                max_results=playlist_length * 2  # Busca mais para ter opções
            )
            
            # Seleciona tracks para playlist
            playlist_tracks = []
            for track in similar_tracks:
                if len(playlist_tracks) >= playlist_length:
                    break
                
                # Evita duplicar seeds
                if track['id'] not in seed_tracks:
                    playlist_tracks.append(track)
            
            return playlist_tracks
            
        except Exception as e:
            logger.error(f"Erro na recomendação de playlist: {e}")
            return []
