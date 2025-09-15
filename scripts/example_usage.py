#!/usr/bin/env python3
"""
Exemplo de uso do Spotify Energy Analyzer
Este script demonstra como usar as principais funcionalidades do sistema
"""

import os
from search_engine import AdvancedSearchEngine
from spotify_client import SpotifyTrackAnalyzer
from batch_processor import BatchProcessor

def main():
    """
    Função principal com exemplos de uso
    """
    print("🎵 Spotify Energy Analyzer - Exemplos de Uso")
    print("=" * 50)
    
    # Inicializa componentes
    search_engine = AdvancedSearchEngine()
    spotify_analyzer = SpotifyTrackAnalyzer()
    batch_processor = BatchProcessor()
    
    # Exemplo 1: Busca inteligente por energia
    print("\n1. 🔍 Busca Inteligente por Energia")
    print("-" * 30)
    
    results = search_engine.smart_energy_search(
        query="rock",
        target_energy=0.8,
        energy_tolerance=0.1,
        key_preferences=[0, 7],  # C e G
        mode_preferences=[1],    # Maior
        max_results=20
    )
    
    print(f"Encontrados {len(results['tracks'])} tracks")
    if results['tracks']:
        print("Primeiros 3 resultados:")
        for i, track in enumerate(results['tracks'][:3]):
            features = track['audio_features']
            print(f"  {i+1}. {track['name']} - {', '.join([a['name'] for a in track['artists']])}")
            print(f"     Energia: {features['energy']:.2f}, Tonalidade: {features['key']}, Modo: {features['mode']}")
    
    # Exemplo 2: Análise de padrões de energia
    print("\n2. 📊 Análise de Padrões de Energia")
    print("-" * 30)
    
    # Lista de IDs de exemplo (você pode substituir por IDs reais)
    example_track_ids = [
        "4iV5W9uYEdYUVa79Axb7Rh",  # Never Gonna Give You Up
        "6n3pFF9l6ykn46VJs0dOPH",  # Bohemian Rhapsody
        "3n3Ppam7vgaVa1iaRUc9LJ"   # Imagine Dragons - Thunder
    ]
    
    patterns = search_engine.analyze_energy_patterns(example_track_ids)
    if patterns:
        print(f"Análise de {patterns['total_tracks']} tracks:")
        energy_stats = patterns['energy_statistics']
        print(f"  Energia média: {energy_stats['mean']:.3f}")
        print(f"  Energia mínima: {energy_stats['min']:.3f}")
        print(f"  Energia máxima: {energy_stats['max']:.3f}")
        print(f"  Desvio padrão: {energy_stats['std']:.3f}")
    
    # Exemplo 3: Busca paralela por faixas de energia
    print("\n3. ⚡ Busca Paralela por Faixas de Energia")
    print("-" * 30)
    
    energy_ranges = [(0.0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 1.0)]
    parallel_results = batch_processor.parallel_search_by_energy_ranges(
        query="electronic",
        energy_ranges=energy_ranges,
        tracks_per_range=5
    )
    
    for range_name, tracks in parallel_results.items():
        print(f"  {range_name}: {len(tracks)} tracks")
    
    # Exemplo 4: Recomendação de playlist por energia
    print("\n4. 🎼 Recomendação de Playlist por Energia")
    print("-" * 30)
    
    # Usa os mesmos IDs de exemplo
    playlist_recommendations = search_engine.recommend_energy_playlist(
        seed_tracks=example_track_ids,
        target_energy=0.7,
        energy_variance=0.1,
        playlist_length=10
    )
    
    print(f"Recomendações baseadas em energia 0.7:")
    for i, track in enumerate(playlist_recommendations[:5]):
        features = track['audio_features']
        print(f"  {i+1}. {track['name']} - Energia: {features['energy']:.2f}")
    
    # Exemplo 5: Análise em massa
    print("\n5. 📈 Análise em Massa")
    print("-" * 30)
    
    bulk_analysis = batch_processor.bulk_energy_analysis(
        track_ids=example_track_ids,
        energy_thresholds=[0.3, 0.6, 0.8]
    )
    
    if bulk_analysis:
        print(f"Análise de {bulk_analysis['total_tracks']} tracks:")
        print(f"  Energia média: {bulk_analysis['avg_energy']:.3f}")
        print("  Categorias:")
        for category, data in bulk_analysis['categories'].items():
            print(f"    {category}: {data['count']} tracks ({data['percentage']:.1f}%)")
    
    print("\n✅ Exemplos concluídos!")
    print("\nPara usar a interface web, execute: python app.py")
    print("Para configurar as credenciais do Spotify, crie um arquivo .env com:")
    print("SPOTIPY_CLIENT_ID=seu_client_id")
    print("SPOTIPY_CLIENT_SECRET=seu_client_secret")

def demo_web_interface():
    """
    Demonstra como usar a interface web programaticamente
    """
    print("\n🌐 Interface Web")
    print("-" * 15)
    print("Para iniciar a interface web:")
    print("1. Configure suas credenciais do Spotify no arquivo .env")
    print("2. Execute: python app.py")
    print("3. Acesse: http://localhost:8050")
    print("\nFuncionalidades da interface:")
    print("- Busca inteligente por energia e tonalidade")
    print("- Análise visual de distribuições")
    print("- Análise de playlists")
    print("- Estatísticas detalhadas")

if __name__ == "__main__":
    # Verifica se as credenciais estão configuradas
    if not os.getenv('SPOTIPY_CLIENT_ID') or not os.getenv('SPOTIPY_CLIENT_SECRET'):
        print("⚠️  Credenciais do Spotify não configuradas!")
        print("Crie um arquivo .env com suas credenciais:")
        print("SPOTIPY_CLIENT_ID=seu_client_id")
        print("SPOTIPY_CLIENT_SECRET=seu_client_secret")
        print("\nVocê pode obter as credenciais em: https://developer.spotify.com/dashboard")
        demo_web_interface()
    else:
        main()
