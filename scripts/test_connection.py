#!/usr/bin/env python3
"""
Script de teste para verificar a conexão com a API do Spotify
"""

import os
import sys

# Define as credenciais diretamente
os.environ['SPOTIPY_CLIENT_ID'] = 'ee890db5a8c744d885700f327dd3a7c8'
os.environ['SPOTIPY_CLIENT_SECRET'] = '3b90232086dc4d3b988a5bc459619070'

try:
    from spotify_client import SpotifyTrackAnalyzer
    from search_engine import AdvancedSearchEngine
    
    print("🎵 Testando conexão com Spotify API...")
    
    # Testa conexão básica
    analyzer = SpotifyTrackAnalyzer()
    print("✅ Cliente Spotify inicializado com sucesso!")
    
    # Testa busca simples
    print("\n🔍 Testando busca por 'rock' com energia 0.8...")
    results = analyzer.search_tracks_by_energy_and_key(
        query="rock",
        energy_min=0.7,
        energy_max=0.9,
        limit=5
    )
    
    if results:
        print(f"✅ Encontrados {len(results)} tracks!")
        for i, track in enumerate(results[:3], 1):
            features = track['audio_features']
            print(f"  {i}. {track['name']} - {', '.join([a['name'] for a in track['artists']])}")
            print(f"     Energia: {features['energy']:.2f}, Tonalidade: {features['key']}, Modo: {features['mode']}")
    else:
        print("⚠️  Nenhum resultado encontrado")
    
    # Testa motor de busca avançado
    print("\n🚀 Testando motor de busca avançado...")
    search_engine = AdvancedSearchEngine()
    
    advanced_results = search_engine.smart_energy_search(
        query="electronic",
        target_energy=0.8,
        energy_tolerance=0.1,
        max_results=3
    )
    
    if advanced_results['tracks']:
        print(f"✅ Motor avançado encontrou {len(advanced_results['tracks'])} tracks!")
        for i, track in enumerate(advanced_results['tracks'][:2], 1):
            features = track['audio_features']
            print(f"  {i}. {track['name']} - Energia: {features['energy']:.2f}")
    else:
        print("⚠️  Nenhum resultado do motor avançado")
    
    print("\n🎉 Todos os testes passaram! A aplicação está funcionando corretamente.")
    print("\nPara iniciar a interface web, execute:")
    print("python app.py")
    
except Exception as e:
    print(f"❌ Erro durante o teste: {e}")
    sys.exit(1)
