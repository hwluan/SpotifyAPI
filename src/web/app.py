import dash
from dash import dcc, html, Input, Output, State, callback_context, dash_table
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import json
from typing import Dict, List, Any
import logging

from src.search.search_engine import AdvancedSearchEngine
from src.services.spotify_client import SpotifyTrackAnalyzer
from src.search.batch_processor import BatchProcessor

# Configuração do logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicializa o app Dash
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Spotify Energy Analyzer"

# Inicializa componentes
search_engine = AdvancedSearchEngine()
spotify_analyzer = SpotifyTrackAnalyzer()
batch_processor = BatchProcessor()

# Layout principal
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("🎵 Spotify Energy Analyzer", className="text-center mb-4"),
            html.P("Refine sua pesquisa por tracks baseada em energia e tonalidade específica", 
                   className="text-center text-muted mb-4")
        ])
    ]),
    
    # Seção de busca
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("🔍 Busca Inteligente por Energia"),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Termo de Busca"),
                            dbc.Input(
                                id="search-query",
                                placeholder="Ex: rock, jazz, electronic...",
                                value="rock"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Energia Alvo"),
                            dcc.Slider(
                                id="target-energy",
                                min=0, max=1, step=0.1, value=0.7,
                                marks={i/10: f"{i/10:.1f}" for i in range(0, 11, 2)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], md=6)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Tolerância de Energia"),
                            dcc.Slider(
                                id="energy-tolerance",
                                min=0.05, max=0.3, step=0.05, value=0.1,
                                marks={i/20: f"{i/20:.2f}" for i in range(1, 7, 2)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Tonalidades Preferidas"),
                            dcc.Dropdown(
                                id="key-preferences",
                                options=[
                                    {"label": "C", "value": 0},
                                    {"label": "C#", "value": 1},
                                    {"label": "D", "value": 2},
                                    {"label": "D#", "value": 3},
                                    {"label": "E", "value": 4},
                                    {"label": "F", "value": 5},
                                    {"label": "F#", "value": 6},
                                    {"label": "G", "value": 7},
                                    {"label": "G#", "value": 8},
                                    {"label": "A", "value": 9},
                                    {"label": "A#", "value": 10},
                                    {"label": "B", "value": 11}
                                ],
                                multi=True,
                                placeholder="Selecione tonalidades..."
                            )
                        ], md=6)
                    ], className="mb-3"),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Modo"),
                            dcc.Dropdown(
                                id="mode-preferences",
                                options=[
                                    {"label": "Menor", "value": 0},
                                    {"label": "Maior", "value": 1}
                                ],
                                multi=True,
                                placeholder="Selecione modos..."
                            )
                        ], md=4),
                        dbc.Col([
                            dbc.Label("BPM (Tempo)"),
                            dcc.RangeSlider(
                                id="tempo-range",
                                min=40, max=220, step=1, value=[80, 160],
                                marks={i: str(i) for i in range(40, 221, 20)}
                            )
                        ], md=4),
                        dbc.Col([
                            dbc.Label("Máximo de Resultados"),
                            dbc.Input(
                                id="max-results",
                                type="number",
                                min=10, max=100, value=50
                            )
                        ], md=4)
                    ], className="mb-3"),
                    
                    dbc.Button(
                        "🔍 Buscar Tracks",
                        id="search-button",
                        color="primary",
                        size="lg",
                        className="w-100"
                    )
                ])
            ])
        ], md=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📊 Análise de Playlist"),
                dbc.CardBody([
                    dbc.Label("ID da Playlist"),
                    dbc.Input(
                        id="playlist-id",
                        placeholder="Ex: 37i9dQZF1DXcBWIGoYBM5M",
                        className="mb-3"
                    ),
                    dbc.Button(
                        "📈 Analisar Playlist",
                        id="analyze-playlist-button",
                        color="info",
                        size="lg",
                        className="w-100"
                    )
                ])
            ])
        ], md=6)
    ], className="mb-4"),
    
    # Seção de resultados
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📋 Resultados da Busca"),
                dbc.CardBody([
                    html.Div(id="search-results")
                ])
            ])
        ])
    ], className="mb-4"),
    
    # Seção de gráficos
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📈 Análise de Energia"),
                dbc.CardBody([
                    dcc.Graph(id="energy-distribution-chart")
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("🎼 Distribuição de Tonalidades"),
                dbc.CardBody([
                    dcc.Graph(id="key-distribution-chart")
                ])
            ])
        ], md=6)
    ], className="mb-4"),
    
    # Seção de estatísticas
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📊 Estatísticas Detalhadas"),
                dbc.CardBody([
                    html.Div(id="detailed-stats")
                ])
            ])
        ])
    ])
], fluid=True)

# Callbacks
@app.callback(
    [Output("search-results", "children"),
     Output("energy-distribution-chart", "figure"),
     Output("key-distribution-chart", "figure"),
     Output("detailed-stats", "children")],
    [Input("search-button", "n_clicks")],
    [State("search-query", "value"),
     State("target-energy", "value"),
     State("energy-tolerance", "value"),
     State("key-preferences", "value"),
     State("mode-preferences", "value"),
     State("tempo-range", "value"),
     State("max-results", "value")]
)
def perform_search(n_clicks, query, target_energy, tolerance, key_prefs, mode_prefs, tempo_range, max_results):
    if not n_clicks or not query:
        return "", {}, {}, ""
    
    try:
        # Monta filtros adicionais incluindo tempo (BPM)
        additional_filters = {}
        if tempo_range and isinstance(tempo_range, list) and len(tempo_range) == 2:
            additional_filters['tempo'] = (tempo_range[0], tempo_range[1])

        # Realiza busca inteligente
        results = search_engine.smart_energy_search(
            query=query,
            target_energy=target_energy,
            energy_tolerance=tolerance,
            key_preferences=key_prefs,
            mode_preferences=mode_prefs,
            additional_filters=additional_filters,
            max_results=max_results or 50
        )
        
        tracks = results.get('tracks', [])
        stats = results.get('statistics', {})
        
        # Cria tabela de resultados
        if tracks:
            table_data = []
            for track in tracks:
                features = track.get('audio_features', {})
                table_data.append({
                    'Nome': track['name'],
                    'Artista': ', '.join([artist['name'] for artist in track['artists']]),
                    'Energia': f"{features.get('energy', 0):.2f}",
                    'Tonalidade': f"{search_engine.key_names.get(features.get('key', 0), 'N/A')}",
                    'Modo': search_engine.mode_names.get(features.get('mode', 0), 'N/A'),
                    'Danceability': f"{features.get('danceability', 0):.2f}",
                    'Valence': f"{features.get('valence', 0):.2f}"
                })
            
            results_table = dash_table.DataTable(
                data=table_data,
                columns=[{"name": i, "id": i} for i in table_data[0].keys()],
                style_cell={'textAlign': 'left', 'padding': '10px'},
                style_header={'backgroundColor': 'rgb(30, 30, 30)', 'color': 'white'},
                style_data={'backgroundColor': 'rgb(50, 50, 50)', 'color': 'white'},
                page_size=10,
                sort_action="native"
            )
        else:
            results_table = html.P("Nenhum resultado encontrado.", className="text-muted")
        
        # Gráfico de distribuição de energia
        if tracks:
            energies = [t['audio_features']['energy'] for t in tracks if 'audio_features' in t]
            energy_fig = px.histogram(
                x=energies,
                nbins=20,
                title="Distribuição de Energia",
                labels={'x': 'Energia', 'y': 'Frequência'},
                color_discrete_sequence=['#1DB954']
            )
            energy_fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
        else:
            energy_fig = {}
        
        # Gráfico de distribuição de tonalidades
        if tracks and 'key_distribution' in stats:
            key_dist = stats['key_distribution']
            if key_dist:
                key_fig = px.pie(
                    values=list(key_dist.values()),
                    names=list(key_dist.keys()),
                    title="Distribuição de Tonalidades"
                )
                key_fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='white'
                )
            else:
                key_fig = {}
        else:
            key_fig = {}
        
        # Estatísticas detalhadas
        if stats:
            energy_stats = stats.get('energy_statistics', {})
            stats_content = [
                html.H5("Estatísticas de Energia"),
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4(f"{energy_stats.get('avg_energy', 0):.3f}", className="text-primary"),
                                html.P("Energia Média", className="mb-0")
                            ])
                        ])
                    ], md=3),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4(f"{energy_stats.get('min_energy', 0):.3f}", className="text-success"),
                                html.P("Energia Mínima", className="mb-0")
                            ])
                        ])
                    ], md=3),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4(f"{energy_stats.get('max_energy', 0):.3f}", className="text-warning"),
                                html.P("Energia Máxima", className="mb-0")
                            ])
                        ])
                    ], md=3),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4(f"{energy_stats.get('avg_distance_from_target', 0):.3f}", className="text-info"),
                                html.P("Distância Média do Alvo", className="mb-0")
                            ])
                        ])
                    ], md=3)
                ])
            ]
        else:
            stats_content = html.P("Execute uma busca para ver as estatísticas.", className="text-muted")
        
        return results_table, energy_fig, key_fig, stats_content
        
    except Exception as e:
        logger.error(f"Erro na busca: {e}")
        return html.Div([
            dbc.Alert(f"Erro na busca: {str(e)}", color="danger")
        ]), {}, {}, ""

@app.callback(
    Output("search-results", "children", allow_duplicate=True),
    [Input("analyze-playlist-button", "n_clicks")],
    [State("playlist-id", "value")],
    prevent_initial_call=True
)
def analyze_playlist(n_clicks, playlist_id):
    if not n_clicks or not playlist_id:
        return ""
    
    try:
        # Analisa playlist
        energy_ranges = [(0.0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 1.0)]
        analysis = spotify_analyzer.analyze_playlist_by_energy(
            playlist_id=playlist_id,
            energy_ranges=energy_ranges
        )
        
        if not analysis:
            return dbc.Alert("Playlist não encontrada ou erro na análise.", color="warning")
        
        # Cria visualização dos resultados
        results_content = []
        for category, tracks in analysis.items():
            if tracks:
                results_content.append(
                    dbc.Card([
                        dbc.CardHeader(f"{category} ({len(tracks)} tracks)"),
                        dbc.CardBody([
                            html.Ul([
                                html.Li(f"{track['name']} - {', '.join(track['artists'])}")
                                for track in tracks[:10]  # Mostra apenas os primeiros 10
                            ])
                        ])
                    ], className="mb-3")
                )
        
        return results_content
        
    except Exception as e:
        logger.error(f"Erro na análise da playlist: {e}")
        return dbc.Alert(f"Erro na análise: {str(e)}", color="danger")

if __name__ == "__main__":
    app.run_server(debug=True, host='0.0.0.0', port=8050)
