# 🎵 Spotify Energy Analyzer

Um aplicativo avançado para refinar pesquisas de tracks do Spotify com base em energia e tonalidade específica, otimizado para processamento em massa eficiente.

## ✨ Funcionalidades

- **🔍 Busca Inteligente**: Pesquisa tracks por energia e tonalidade específica
- **⚡ Processamento em Massa**: Análise eficiente de grandes volumes de tracks
- **📊 Análise Visual**: Gráficos e estatísticas detalhadas
- **🎼 Análise de Playlists**: Categorização automática por energia
- **🚀 Cache Inteligente**: Otimização de performance com Redis
- **🌐 Interface Web**: Dashboard interativo com Dash

## 🚀 Instalação

1. **Clone o repositório**:
```bash
git clone <seu-repositorio>
cd spotifyAPI
```

2. **Instale as dependências**:
```bash
pip install -r requirements.txt
```

3. **Configure as credenciais do Spotify**:
   - Acesse [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
   - Crie uma nova aplicação
   - Copie o Client ID e Client Secret
   - Crie um arquivo `.env` na raiz do projeto:

```env
SPOTIPY_CLIENT_ID=seu_client_id_aqui
SPOTIPY_CLIENT_SECRET=seu_client_secret_aqui
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
REDIS_URL=redis://localhost:6379/0
FLASK_ENV=development
FLASK_DEBUG=True
```

4. **Instale Redis (opcional, para cache)**:
```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS
brew install redis

# Windows
# Baixe e instale do site oficial do Redis
```

## 🎯 Uso Rápido

### Interface Web (Recomendado)
```bash
python app.py
```
Acesse: http://localhost:8050

### Uso Programático
```python
from search_engine import AdvancedSearchEngine

# Inicializa o motor de busca
search_engine = AdvancedSearchEngine()

# Busca tracks com energia específica
results = search_engine.smart_energy_search(
    query="rock",
    target_energy=0.8,
    energy_tolerance=0.1,
    key_preferences=[0, 7],  # C e G
    mode_preferences=[1],    # Maior
    max_results=50
)

print(f"Encontrados {len(results['tracks'])} tracks")
```

### Exemplo Completo
```bash
python example_usage.py
```

## 📚 Documentação da API

### AdvancedSearchEngine

#### `smart_energy_search()`
Busca inteligente baseada em energia com filtros avançados.

**Parâmetros:**
- `query` (str): Termo de busca
- `target_energy` (float): Energia alvo (0.0-1.0)
- `energy_tolerance` (float): Tolerância para energia
- `key_preferences` (List[int]): Tonalidades preferidas (0-11)
- `mode_preferences` (List[int]): Modos preferidos (0=menor, 1=maior)
- `max_results` (int): Número máximo de resultados

**Retorna:**
```python
{
    'tracks': [...],           # Lista de tracks encontradas
    'statistics': {...},       # Estatísticas da busca
    'search_params': {...}     # Parâmetros utilizados
}
```

#### `analyze_energy_patterns()`
Analisa padrões de energia em uma coleção de tracks.

**Parâmetros:**
- `track_ids` (List[str]): Lista de IDs dos tracks
- `time_bins` (int): Número de bins temporais

**Retorna:**
```python
{
    'total_tracks': int,
    'energy_statistics': {...},
    'category_distribution': {...},
    'correlations': {...},
    'key_energy_analysis': {...}
}
```

### BatchProcessor

#### `parallel_search_by_energy_ranges()`
Busca paralela por diferentes faixas de energia.

**Parâmetros:**
- `query` (str): Termo de busca
- `energy_ranges` (List[tuple]): Lista de tuplas (min, max) para energia
- `key_preferences` (List[int]): Tonalidades preferidas
- `tracks_per_range` (int): Tracks por faixa de energia

### SpotifyTrackAnalyzer

#### `search_tracks_by_energy_and_key()`
Busca tracks com filtros específicos de energia e tonalidade.

#### `analyze_playlist_by_energy()`
Analisa uma playlist e categoriza tracks por energia.

## 🎨 Interface Web

A interface web oferece:

- **Busca Inteligente**: Controles deslizantes para energia e tolerância
- **Filtros Avançados**: Seleção de tonalidades e modos
- **Análise de Playlists**: Upload de IDs de playlist para análise
- **Visualizações**: Gráficos de distribuição de energia e tonalidades
- **Estatísticas**: Métricas detalhadas dos resultados

### Funcionalidades da Interface:

1. **Busca por Energia**: Ajuste a energia alvo e tolerância
2. **Filtros de Tonalidade**: Selecione tonalidades específicas
3. **Análise de Playlist**: Cole o ID de uma playlist para análise
4. **Visualizações**: Gráficos interativos dos resultados
5. **Exportação**: Dados em formato tabular

## ⚡ Otimizações de Performance

### Cache Inteligente
- Cache de features de áudio (1 hora)
- Cache de resultados de busca (30 minutos)
- Cache de análises de playlist (1 hora)

### Processamento em Lote
- Processamento paralelo de múltiplas faixas de energia
- Rate limiting automático para evitar limites da API
- Processamento assíncrono para melhor performance

### Estratégias de Busca
- Busca paralela por faixas de energia
- Remoção automática de duplicatas
- Ordenação por proximidade da energia alvo

## 🔧 Configuração Avançada

### Variáveis de Ambiente
```env
# Spotify API
SPOTIPY_CLIENT_ID=seu_client_id
SPOTIPY_CLIENT_SECRET=seu_client_secret
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback

# Redis (opcional)
REDIS_URL=redis://localhost:6379/0

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=sua_chave_secreta
```

### Configurações de Performance
```python
# Em config.py
MAX_BATCH_SIZE = 100          # Tamanho máximo do lote
RATE_LIMIT_DELAY = 0.1        # Delay entre requests (segundos)
CACHE_DEFAULT_TIMEOUT = 300   # Timeout do cache (segundos)
```

## 📊 Exemplos de Uso

### Busca por Energia Alta
```python
results = search_engine.smart_energy_search(
    query="electronic dance",
    target_energy=0.9,
    energy_tolerance=0.05,
    max_results=30
)
```

### Análise de Playlist
```python
analysis = spotify_analyzer.analyze_playlist_by_energy(
    playlist_id="37i9dQZF1DXcBWIGoYBM5M",
    energy_ranges=[(0.0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 1.0)]
)
```

### Processamento em Massa
```python
bulk_results = batch_processor.bulk_energy_analysis(
    track_ids=["4iV5W9uYEdYUVa79Axb7Rh", "6n3pFF9l6ykn46VJs0dOPH"],
    energy_thresholds=[0.3, 0.6, 0.8]
)
```

## 🐛 Solução de Problemas

### Erro de Autenticação
- Verifique se as credenciais estão corretas no arquivo `.env`
- Certifique-se de que a aplicação está registrada no Spotify Developer Dashboard

### Erro de Redis
- O Redis é opcional; o sistema funciona sem ele usando cache em memória
- Para instalar Redis, siga as instruções de instalação acima

### Limites da API
- O sistema implementa rate limiting automático
- Para uso intensivo, considere aumentar os delays em `config.py`

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🙏 Agradecimentos

- [Spotify Web API](https://developer.spotify.com/documentation/web-api/)
- [Spotipy](https://spotipy.readthedocs.io/) - Biblioteca Python para Spotify
- [Dash](https://dash.plotly.com/) - Framework web para Python
- [Redis](https://redis.io/) - Sistema de cache

## 📞 Suporte

Para dúvidas ou problemas:
1. Abra uma issue no GitHub
2. Consulte a documentação da API do Spotify
3. Verifique os logs de erro no console

---

**Desenvolvido com ❤️ para análise musical eficiente**
