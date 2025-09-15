#!/usr/bin/env python3
"""
Script de configuração e inicialização do Spotify Energy Analyzer
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 ou superior é necessário")
        print(f"Versão atual: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detectado")
    return True

def install_requirements():
    """Instala as dependências do requirements.txt"""
    try:
        print("📦 Instalando dependências...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependências instaladas com sucesso")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def create_env_file():
    """Cria arquivo .env se não existir"""
    env_file = Path(".env")
    if env_file.exists():
        print("✅ Arquivo .env já existe")
        return True
    
    print("📝 Criando arquivo .env...")
    env_content = """# Spotify API Credentials
SPOTIPY_CLIENT_ID=ee890db5a8c744d885700f327dd3a7c8
SPOTIPY_CLIENT_SECRET=your_spotify_client_secret_here
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback

# Redis Configuration (opcional)
REDIS_URL=redis://localhost:6379/0

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
"""
    
    with open(env_file, "w") as f:
        f.write(env_content)
    
    print("✅ Arquivo .env criado")
    print("⚠️  Configure suas credenciais do Spotify no arquivo .env")
    return True

def check_spotify_credentials():
    """Verifica se as credenciais do Spotify estão configuradas"""
    from dotenv import load_dotenv
    load_dotenv()
    
    client_id = os.getenv('SPOTIPY_CLIENT_ID')
    client_secret = os.getenv('SPOTIPY_CLIENT_SECRET')
    
    if not client_id or client_id == 'your_spotify_client_id_here':
        print("⚠️  SPOTIPY_CLIENT_ID não configurado")
        return False
    
    if not client_secret or client_secret == 'your_spotify_client_secret_here':
        print("⚠️  SPOTIPY_CLIENT_SECRET não configurado")
        return False
    
    print("✅ Credenciais do Spotify configuradas")
    return True

def test_spotify_connection():
    """Testa a conexão com a API do Spotify"""
    try:
        from spotify_client import SpotifyTrackAnalyzer
        print("🔗 Testando conexão com Spotify API...")
        
        analyzer = SpotifyTrackAnalyzer()
        # Testa com uma busca simples
        results = analyzer.sp.search("test", type="track", limit=1)
        
        if results and results['tracks']['items']:
            print("✅ Conexão com Spotify API funcionando")
            return True
        else:
            print("⚠️  Conexão com Spotify API pode ter problemas")
            return False
            
    except Exception as e:
        print(f"❌ Erro na conexão com Spotify API: {e}")
        return False

def check_redis_connection():
    """Verifica se o Redis está disponível"""
    try:
        import redis
        from config import Config
        
        config = Config()
        r = redis.from_url(config.REDIS_URL)
        r.ping()
        print("✅ Redis disponível")
        return True
    except Exception as e:
        print(f"⚠️  Redis não disponível: {e}")
        print("   O sistema funcionará com cache em memória")
        return False

def run_example():
    """Executa o exemplo de uso"""
    try:
        print("🎵 Executando exemplo de uso...")
        subprocess.check_call([sys.executable, "example_usage.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar exemplo: {e}")
        return False

def main():
    """Função principal de configuração"""
    print("🎵 Spotify Energy Analyzer - Setup")
    print("=" * 40)
    
    # Verifica versão do Python
    if not check_python_version():
        return False
    
    # Instala dependências
    if not install_requirements():
        return False
    
    # Cria arquivo .env
    if not create_env_file():
        return False
    
    # Verifica credenciais do Spotify
    spotify_configured = check_spotify_credentials()
    
    # Testa conexão se credenciais estão configuradas
    if spotify_configured:
        test_spotify_connection()
    
    # Verifica Redis
    check_redis_connection()
    
    print("\n" + "=" * 40)
    print("🎉 Setup concluído!")
    
    if not spotify_configured:
        print("\n📋 Próximos passos:")
        print("1. Obtenha suas credenciais em: https://developer.spotify.com/dashboard")
        print("2. Configure SPOTIPY_CLIENT_ID e SPOTIPY_CLIENT_SECRET no arquivo .env")
        print("3. Execute: python app.py")
    else:
        print("\n🚀 Para iniciar a aplicação:")
        print("   python app.py")
        print("\n🌐 Acesse: http://localhost:8050")
        
        # Pergunta se quer executar o exemplo
        try:
            response = input("\n❓ Executar exemplo de uso? (y/n): ").lower()
            if response in ['y', 'yes', 's', 'sim']:
                run_example()
        except KeyboardInterrupt:
            print("\n👋 Setup finalizado!")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Setup cancelado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro durante o setup: {e}")
        sys.exit(1)
