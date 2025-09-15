import redis
import json
import pickle
import hashlib
from typing import Any, Optional, Dict, List
import logging
from src.config.config import Config

logger = logging.getLogger(__name__)

class CacheManager:
    """
    Gerenciador de cache para otimizar consultas à API do Spotify
    """
    
    def __init__(self):
        self.config = Config()
        try:
            self.redis_client = redis.from_url(self.config.REDIS_URL)
            self.redis_client.ping()  # Testa conexão
            logger.info("Conectado ao Redis com sucesso")
        except Exception as e:
            logger.warning(f"Redis não disponível, usando cache em memória: {e}")
            self.redis_client = None
            self.memory_cache = {}
    
    def _generate_key(self, prefix: str, *args) -> str:
        """Gera chave única para cache"""
        key_data = f"{prefix}:{':'.join(str(arg) for arg in args)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        try:
            if self.redis_client:
                cached_data = self.redis_client.get(key)
                if cached_data:
                    return pickle.loads(cached_data)
            else:
                return self.memory_cache.get(key)
        except Exception as e:
            logger.error(f"Erro ao recuperar do cache: {e}")
        return None
    
    def set(self, key: str, value: Any, timeout: int = None) -> bool:
        """Armazena valor no cache"""
        try:
            if timeout is None:
                timeout = self.config.CACHE_DEFAULT_TIMEOUT
            
            if self.redis_client:
                serialized_data = pickle.dumps(value)
                return self.redis_client.setex(key, timeout, serialized_data)
            else:
                self.memory_cache[key] = value
                return True
        except Exception as e:
            logger.error(f"Erro ao armazenar no cache: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        try:
            if self.redis_client:
                return bool(self.redis_client.delete(key))
            else:
                if key in self.memory_cache:
                    del self.memory_cache[key]
                    return True
        except Exception as e:
            logger.error(f"Erro ao deletar do cache: {e}")
        return False
    
    def cache_audio_features(self, track_ids: List[str], features: Dict[str, Dict]) -> None:
        """Cache features de áudio por track ID"""
        for track_id, feature in features.items():
            key = self._generate_key("audio_features", track_id)
            self.set(key, feature, timeout=3600)  # 1 hora
    
    def get_cached_audio_features(self, track_ids: List[str]) -> Dict[str, Dict]:
        """Recupera features de áudio do cache"""
        cached_features = {}
        uncached_ids = []
        
        for track_id in track_ids:
            key = self._generate_key("audio_features", track_id)
            cached_feature = self.get(key)
            if cached_feature:
                cached_features[track_id] = cached_feature
            else:
                uncached_ids.append(track_id)
        
        return cached_features, uncached_ids
    
    def cache_search_results(self, query: str, filters: Dict, results: List[Dict]) -> None:
        """Cache resultados de busca"""
        key = self._generate_key("search", query, json.dumps(filters, sort_keys=True))
        self.set(key, results, timeout=1800)  # 30 minutos
    
    def get_cached_search_results(self, query: str, filters: Dict) -> Optional[List[Dict]]:
        """Recupera resultados de busca do cache"""
        key = self._generate_key("search", query, json.dumps(filters, sort_keys=True))
        return self.get(key)
    
    def cache_playlist_analysis(self, playlist_id: str, analysis: Dict) -> None:
        """Cache análise de playlist"""
        key = self._generate_key("playlist_analysis", playlist_id)
        self.set(key, analysis, timeout=3600)  # 1 hora
    
    def get_cached_playlist_analysis(self, playlist_id: str) -> Optional[Dict]:
        """Recupera análise de playlist do cache"""
        key = self._generate_key("playlist_analysis", playlist_id)
        return self.get(key)
    
    def clear_cache(self, pattern: str = "*") -> int:
        """Limpa cache baseado em padrão"""
        try:
            if self.redis_client:
                keys = self.redis_client.keys(pattern)
                if keys:
                    return self.redis_client.delete(*keys)
            else:
                if pattern == "*":
                    self.memory_cache.clear()
                    return len(self.memory_cache)
                else:
                    # Implementação simples para padrões
                    keys_to_delete = [k for k in self.memory_cache.keys() if pattern.replace("*", "") in k]
                    for key in keys_to_delete:
                        del self.memory_cache[key]
                    return len(keys_to_delete)
        except Exception as e:
            logger.error(f"Erro ao limpar cache: {e}")
        return 0
