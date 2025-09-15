import asyncio
import aiohttp
import time
from typing import List, Dict, Optional, Callable, Any
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.services.spotify_client import SpotifyTrackAnalyzer
from src.services.cache_manager import CacheManager
from src.config.config import Config

logger = logging.getLogger(__name__)

class BatchProcessor:
    """
    Processador em lote para operações eficientes com a API do Spotify
    """
    
    def __init__(self, max_workers: int = 5):
        self.config = Config()
        self.max_workers = max_workers
        self.cache_manager = CacheManager()
        self.spotify_analyzer = SpotifyTrackAnalyzer()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def process_tracks_in_batches(
        self, 
        track_ids: List[str], 
        processor_func: Callable,
        batch_size: int = 100,
        delay_between_batches: float = 0.1
    ) -> List[Any]:
        """
        Processa tracks em lotes para otimizar performance
        
        Args:
            track_ids: Lista de IDs dos tracks
            processor_func: Função para processar cada lote
            batch_size: Tamanho do lote
            delay_between_batches: Delay entre lotes (rate limiting)
            
        Returns:
            Lista de resultados
        """
        results = []
        
        # Divide em lotes
        batches = [track_ids[i:i + batch_size] for i in range(0, len(track_ids), batch_size)]
        
        logger.info(f"Processando {len(track_ids)} tracks em {len(batches)} lotes")
        
        for i, batch in enumerate(batches):
            try:
                logger.info(f"Processando lote {i+1}/{len(batches)} ({len(batch)} tracks)")
                
                # Verifica cache primeiro
                cached_results, uncached_ids = self._get_cached_batch_results(batch, processor_func)
                results.extend(cached_results)
                
                # Processa apenas os não cacheados
                if uncached_ids:
                    batch_results = processor_func(uncached_ids)
                    results.extend(batch_results)
                    
                    # Armazena no cache
                    self._cache_batch_results(uncached_ids, batch_results, processor_func)
                
                # Rate limiting
                if i < len(batches) - 1:  # Não delay no último lote
                    time.sleep(delay_between_batches)
                    
            except Exception as e:
                logger.error(f"Erro no lote {i+1}: {e}")
                continue
        
        return results
    
    def _get_cached_batch_results(self, track_ids: List[str], processor_func: Callable) -> tuple:
        """Recupera resultados cacheados para um lote"""
        if processor_func == self.spotify_analyzer.get_track_audio_features:
            cached_features, uncached_ids = self.cache_manager.get_cached_audio_features(track_ids)
            return list(cached_features.values()), uncached_ids
        
        return [], track_ids
    
    def _cache_batch_results(self, track_ids: List[str], results: List[Any], processor_func: Callable) -> None:
        """Armazena resultados no cache"""
        if processor_func == self.spotify_analyzer.get_track_audio_features:
            features_dict = dict(zip(track_ids, results))
            self.cache_manager.cache_audio_features(track_ids, features_dict)
    
    def parallel_search_by_energy_ranges(
        self, 
        query: str, 
        energy_ranges: List[tuple],
        key_preferences: Optional[List[int]] = None,
        tracks_per_range: int = 20
    ) -> Dict[str, List[Dict]]:
        """
        Busca paralela por diferentes faixas de energia
        
        Args:
            query: Termo de busca
            energy_ranges: Lista de tuplas (min, max) para energia
            key_preferences: Tonalidades preferidas
            tracks_per_range: Tracks por faixa de energia
            
        Returns:
            Dicionário com resultados por faixa de energia
        """
        results = {}
        
        # Cria tasks para cada faixa de energia
        futures = []
        for min_energy, max_energy in energy_ranges:
            future = self.executor.submit(
                self._search_energy_range,
                query, min_energy, max_energy, key_preferences, tracks_per_range
            )
            futures.append((f"{min_energy:.1f}-{max_energy:.1f}", future))
        
        # Coleta resultados
        for range_name, future in futures:
            try:
                results[range_name] = future.result(timeout=30)
            except Exception as e:
                logger.error(f"Erro na busca para faixa {range_name}: {e}")
                results[range_name] = []
        
        return results
    
    def _search_energy_range(
        self, 
        query: str, 
        min_energy: float, 
        max_energy: float,
        key_preferences: Optional[List[int]],
        limit: int
    ) -> List[Dict]:
        """Busca tracks em uma faixa específica de energia"""
        try:
            # Verifica cache primeiro
            cache_key = f"energy_search:{query}:{min_energy}:{max_energy}:{key_preferences}:{limit}"
            cached_result = self.cache_manager.get(cache_key)
            if cached_result:
                return cached_result
            
            # Busca na API
            results = self.spotify_analyzer.search_tracks_by_energy_and_key(
                query=query,
                energy_min=min_energy,
                energy_max=max_energy,
                key=key_preferences[0] if key_preferences else None,
                limit=limit
            )
            
            # Filtra por tonalidades se especificado
            if key_preferences and len(key_preferences) > 1:
                filtered_results = []
                for track in results:
                    if track['audio_features']['key'] in key_preferences:
                        filtered_results.append(track)
                results = filtered_results
            
            # Armazena no cache
            self.cache_manager.set(cache_key, results, timeout=1800)
            
            return results
            
        except Exception as e:
            logger.error(f"Erro na busca de energia {min_energy}-{max_energy}: {e}")
            return []
    
    def analyze_multiple_playlists(
        self, 
        playlist_ids: List[str],
        energy_ranges: List[tuple],
        key_preferences: Optional[List[int]] = None
    ) -> Dict[str, Dict]:
        """
        Analisa múltiplas playlists em paralelo
        
        Args:
            playlist_ids: Lista de IDs das playlists
            energy_ranges: Faixas de energia para categorização
            key_preferences: Tonalidades preferidas
            
        Returns:
            Dicionário com análises por playlist
        """
        results = {}
        
        # Cria tasks para cada playlist
        futures = []
        for playlist_id in playlist_ids:
            future = self.executor.submit(
                self._analyze_single_playlist,
                playlist_id, energy_ranges, key_preferences
            )
            futures.append((playlist_id, future))
        
        # Coleta resultados
        for playlist_id, future in futures:
            try:
                results[playlist_id] = future.result(timeout=60)
            except Exception as e:
                logger.error(f"Erro na análise da playlist {playlist_id}: {e}")
                results[playlist_id] = {}
        
        return results
    
    def _analyze_single_playlist(
        self, 
        playlist_id: str,
        energy_ranges: List[tuple],
        key_preferences: Optional[List[int]]
    ) -> Dict:
        """Analisa uma única playlist"""
        try:
            # Verifica cache
            cached_analysis = self.cache_manager.get_cached_playlist_analysis(playlist_id)
            if cached_analysis:
                return cached_analysis
            
            # Analisa playlist
            analysis = self.spotify_analyzer.analyze_playlist_by_energy(
                playlist_id, energy_ranges, key_preferences
            )
            
            # Armazena no cache
            self.cache_manager.cache_playlist_analysis(playlist_id, analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Erro na análise da playlist {playlist_id}: {e}")
            return {}
    
    def bulk_energy_analysis(
        self, 
        track_ids: List[str],
        energy_thresholds: List[float] = [0.3, 0.6, 0.8]
    ) -> Dict[str, Any]:
        """
        Análise em massa de energia para uma lista de tracks
        
        Args:
            track_ids: Lista de IDs dos tracks
            energy_thresholds: Limiares para categorização de energia
            
        Returns:
            Estatísticas e categorização por energia
        """
        try:
            # Obtém features de áudio em lotes
            all_features = {}
            batches = [track_ids[i:i + 100] for i in range(0, len(track_ids), 100)]
            
            for batch in batches:
                features = self.spotify_analyzer.get_track_audio_features(batch)
                all_features.update(features)
                time.sleep(0.1)  # Rate limiting
            
            # Analisa distribuição de energia
            energy_values = [f['energy'] for f in all_features.values() if f]
            
            if not energy_values:
                return {}
            
            # Categoriza por energia
            categories = {}
            for i, threshold in enumerate(energy_thresholds):
                if i == 0:
                    category_name = f"Baixa (0.0-{threshold})"
                    filtered_features = {k: v for k, v in all_features.items() 
                                       if v and 0.0 <= v['energy'] <= threshold}
                elif i == len(energy_thresholds) - 1:
                    category_name = f"Alta ({threshold}-1.0)"
                    filtered_features = {k: v for k, v in all_features.items() 
                                       if v and threshold < v['energy'] <= 1.0}
                else:
                    prev_threshold = energy_thresholds[i-1]
                    category_name = f"Média ({prev_threshold}-{threshold})"
                    filtered_features = {k: v for k, v in all_features.items() 
                                       if v and prev_threshold < v['energy'] <= threshold}
                
                categories[category_name] = {
                    'count': len(filtered_features),
                    'percentage': len(filtered_features) / len(energy_values) * 100,
                    'avg_energy': sum(f['energy'] for f in filtered_features.values()) / len(filtered_features) if filtered_features else 0
                }
            
            # Estatísticas gerais
            stats = {
                'total_tracks': len(energy_values),
                'avg_energy': sum(energy_values) / len(energy_values),
                'min_energy': min(energy_values),
                'max_energy': max(energy_values),
                'categories': categories
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Erro na análise em massa: {e}")
            return {}
    
    def __del__(self):
        """Limpa recursos"""
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=True)
