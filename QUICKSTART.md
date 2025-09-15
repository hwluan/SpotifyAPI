# 🚀 Quick Start - Spotify Energy Analyzer

## ⚡ Início Rápido (5 minutos)

### 1. Configuração Inicial
```bash
# Clone e entre no diretório
cd spotifyAPI

# Execute o setup automático
python setup.py
```

### 2. Configure suas credenciais do Spotify
1. Acesse: https://developer.spotify.com/dashboard
2. Crie uma nova aplicação
3. Copie Client ID e Client Secret
4. Edite o arquivo `.env`:
```env
SPOTIPY_CLIENT_ID=seu_client_id_aqui
SPOTIPY_CLIENT_SECRET=seu_client_secret_aqui
```

### 3. Inicie a aplicação
```bash
# Interface web (recomendado)
python app.py

# Ou use o script de execução
python run.py web
```

### 4. Acesse a interface
🌐 **http://localhost:8050**

---

## 🎯 Uso Básico

### Interface Web
1. **Busca por Energia**: Ajuste o slider de energia (0.0 = baixa, 1.0 = alta)
2. **Filtros**: Selecione tonalidades e modos preferidos
3. **Resultados**: Veja tracks filtradas com estatísticas
4. **Análise**: Visualize distribuições em gráficos

### Linha de Comando
```bash
# Busca rápida
python run.py search --query "rock" --energy 0.8

# Exemplo completo
python example_usage.py
```

---

## 🔧 Comandos Úteis

```bash
# Setup inicial
python setup.py

# Interface web
python app.py
python run.py web

# Busca via CLI
python run.py search --query "electronic" --energy 0.9 --tolerance 0.05

# Exemplo de uso
python example_usage.py

# Ajuda
python run.py --help
```

---

## 📊 Exemplos de Energia

| Gênero | Energia Típica | Exemplo |
|--------|----------------|---------|
| Ambient | 0.1 - 0.3 | Música relaxante |
| Pop | 0.4 - 0.7 | Música comercial |
| Rock | 0.6 - 0.9 | Música energética |
| EDM | 0.8 - 1.0 | Música de festa |

---

## 🎼 Tonalidades

| Número | Nome | Característica |
|--------|------|----------------|
| 0 | C | Neutra |
| 1 | C# | Aguda |
| 2 | D | Vibrante |
| 3 | D# | Intensa |
| 4 | E | Brilhante |
| 5 | F | Suave |
| 6 | F# | Energética |
| 7 | G | Alegre |
| 8 | G# | Dramática |
| 9 | A | Natural |
| 10 | A# | Melancólica |
| 11 | B | Poderosa |

---

## ⚠️ Solução Rápida de Problemas

### Erro de credenciais
```bash
# Verifique o arquivo .env
cat .env
```

### Erro de dependências
```bash
# Reinstale dependências
pip install -r requirements.txt
```

### Porta ocupada
```bash
# Use porta diferente
python run.py web --port 8051
```

### Redis não disponível
- **Não é problema!** O sistema funciona sem Redis
- Cache será feito em memória

---

## 🎵 Casos de Uso

### 1. Criar Playlist por Energia
- Defina energia alvo (ex: 0.7)
- Ajuste tolerância (ex: 0.1)
- Selecione gênero preferido
- Gere playlist automaticamente

### 2. Analisar Playlist Existente
- Cole ID da playlist
- Veja distribuição de energia
- Identifique padrões musicais

### 3. Encontrar Tracks Similares
- Use tracks de referência
- Defina energia alvo
- Encontre matches perfeitos

---

## 📈 Dicas de Performance

- **Cache**: Use Redis para melhor performance
- **Lotes**: Processe até 100 tracks por vez
- **Rate Limiting**: Sistema automático (0.1s entre requests)
- **Paralelização**: Busca simultânea por faixas de energia

---

## 🆘 Precisa de Ajuda?

1. **Documentação completa**: `README.md`
2. **Exemplos**: `example_usage.py`
3. **Logs**: Verifique o console para erros
4. **Issues**: Abra uma issue no GitHub

---

**🎉 Pronto! Agora você pode refinar suas pesquisas musicais com precisão!**
