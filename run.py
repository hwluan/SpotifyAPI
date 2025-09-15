#!/usr/bin/env python3
"""
Script de execução principal do Spotify Energy Analyzer
"""

import os
import sys
import argparse
from pathlib import Path

def check_environment():
    """Verifica se o ambiente está configurado corretamente"""
    # Verifica se o arquivo .env existe
    if not Path(".env").exists():
        print("❌ Arquivo .env não encontrado")
        print("Execute: python setup.py")
        return False
    
    # Verifica credenciais do Spotify
    from dotenv import load_dotenv
    load_dotenv()
    
    if not os.getenv('SPOTIPY_CLIENT_ID') or not os.getenv('SPOTIPY_CLIENT_SECRET'):
        print("❌ Credenciais do Spotify não configuradas")
        print("Configure SPOTIPY_CLIENT_ID e SPOTIPY_CLIENT_SECRET no arquivo .env")
        return False
    
    return True

def run_web_app(host="0.0.0.0", port=8050, debug=True):
    """Executa a aplicação web"""
    if not check_environment():
        return False
    
    try:
        print(f"🌐 Iniciando aplicação web em http://{host}:{port}")
        print("Pressione Ctrl+C para parar")
        
        from src.web.app import app
        app.run_server(debug=debug, host=host, port=port)
        return True
    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada pelo usuário")
        return True
    except Exception as e:
        print(f"❌ Erro ao iniciar aplicação: {e}")
        return False

def run_example():
    """Executa o exemplo de uso"""
    if not check_environment():
        return False
    
    try:
        from scripts.example_usage import main
        main()
        return True
    except Exception as e:
        print(f"❌ Erro ao executar exemplo: {e}")
        return False

def run_cli_search(query, energy, tolerance=0.1, max_results=20):
    """Executa busca via linha de comando"""
    if not check_environment():
        return False
    
    try:
        from src.search.search_engine import AdvancedSearchEngine
        
        print(f"🔍 Buscando: '{query}' com energia {energy} ± {tolerance}")
        
        search_engine = AdvancedSearchEngine()
        results = search_engine.smart_energy_search(
            query=query,
            target_energy=energy,
            energy_tolerance=tolerance,
            max_results=max_results
        )
        
        tracks = results.get('tracks', [])
        print(f"\n✅ Encontrados {len(tracks)} tracks:")
        
        for i, track in enumerate(tracks[:10], 1):  # Mostra apenas os primeiros 10
            features = track.get('audio_features', {})
            energy_val = features.get('energy', 0)
            key = features.get('key', 0)
            mode = features.get('mode', 0)
            
            key_names = {0: 'C', 1: 'C#', 2: 'D', 3: 'D#', 4: 'E', 5: 'F',
                        6: 'F#', 7: 'G', 8: 'G#', 9: 'A', 10: 'A#', 11: 'B'}
            mode_names = {0: 'Menor', 1: 'Maior'}
            
            print(f"  {i:2d}. {track['name']}")
            print(f"      Artista: {', '.join([a['name'] for a in track['artists']])}")
            print(f"      Energia: {energy_val:.2f} | Tonalidade: {key_names.get(key, 'N/A')} {mode_names.get(mode, 'N/A')}")
            print()
        
        if len(tracks) > 10:
            print(f"  ... e mais {len(tracks) - 10} tracks")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na busca: {e}")
        return False

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description="Spotify Energy Analyzer")
    parser.add_argument("command", choices=["web", "example", "search"], 
                       help="Comando a executar")
    parser.add_argument("--host", default="0.0.0.0", help="Host para aplicação web")
    parser.add_argument("--port", type=int, default=8050, help="Porta para aplicação web")
    parser.add_argument("--debug", action="store_true", help="Modo debug")
    parser.add_argument("--query", help="Termo de busca (para comando search)")
    parser.add_argument("--energy", type=float, help="Energia alvo (0.0-1.0, para comando search)")
    parser.add_argument("--tolerance", type=float, default=0.1, help="Tolerância de energia")
    parser.add_argument("--max-results", type=int, default=20, help="Máximo de resultados")
    
    args = parser.parse_args()
    
    if args.command == "web":
        return run_web_app(args.host, args.port, args.debug)
    elif args.command == "example":
        return run_example()
    elif args.command == "search":
        if not args.query or args.energy is None:
            print("❌ Para busca, especifique --query e --energy")
            print("Exemplo: python run.py search --query 'rock' --energy 0.8")
            return False
        return run_cli_search(args.query, args.energy, args.tolerance, args.max_results)
    
    return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro: {e}")
        sys.exit(1)
