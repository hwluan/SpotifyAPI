#!/usr/bin/env python3
"""
Teste simples da API do Spotify
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

# Define as credenciais
os.environ['SPOTIPY_CLIENT_ID'] = 'ee890db5a8c744d885700f327dd3a7c8'
os.environ['SPOTIPY_CLIENT_SECRET'] = '3b90232086dc4d3b988a5bc459619070'

try:
    print("🎵 Testando conexão básica com Spotify API...")
    
    # Inicializa cliente
    sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials())
    
    # Testa busca básica
    print("🔍 Buscando por 'rock'...")
    results = sp.search(q='rock', type='track', limit=5)
    
    if results['tracks']['items']:
        print(f"✅ Encontrados {len(results['tracks']['items'])} tracks!")
        for i, track in enumerate(results['tracks']['items'], 1):
            print(f"  {i}. {track['name']} - {', '.join([artist['name'] for artist in track['artists']])}")
    else:
        print("⚠️  Nenhum resultado encontrado")
    
    # Testa busca por energia específica
    print("\n🎯 Testando busca por 'electronic' com energia alta...")
    results = sp.search(q='electronic', type='track', limit=10)
    
    if results['tracks']['items']:
        print(f"✅ Encontrados {len(results['tracks']['items'])} tracks de electronic!")
        
        # Tenta obter features de áudio para algumas tracks
        track_ids = [track['id'] for track in results['tracks']['items'][:3]]
        print(f"\n🔊 Tentando obter features de áudio para {len(track_ids)} tracks...")
        
        try:
            features = sp.audio_features(track_ids)
            if features:
                print("✅ Features de áudio obtidas com sucesso!")
                for i, (track, feature) in enumerate(zip(results['tracks']['items'][:3], features), 1):
                    if feature:
                        print(f"  {i}. {track['name']}")
                        print(f"     Energia: {feature['energy']:.2f}")
                        print(f"     Danceability: {feature['danceability']:.2f}")
                        print(f"     Valence: {feature['valence']:.2f}")
                    else:
                        print(f"  {i}. {track['name']} - Features não disponíveis")
            else:
                print("⚠️  Nenhuma feature de áudio obtida")
        except Exception as e:
            print(f"⚠️  Erro ao obter features: {e}")
    
    print("\n🎉 Teste básico concluído!")
    print("A aplicação está funcionando para busca básica.")
    print("Para funcionalidades avançadas, pode ser necessário configurar permissões adicionais.")
    
except Exception as e:
    print(f"❌ Erro durante o teste: {e}")
