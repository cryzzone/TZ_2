import dash
from dash import dcc, html, Input, Output, callback, dash_table
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

df = pd.read_csv('PP12_ISP23_dashboard.csv')
df['date'] = pd.to_datetime(df['date'])

app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = 'Dashboard - Аналитика продаж'
app.index_string = '''
<!DOCTYPE html>
<html>
<head>{%metas%}<title>{%title%}</title>{%favicon%}{%css%}
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { margin: 0 !important; padding: 0 !important; }
.Select-menu-outer { background-color: #181030 !important; border-color: #251a45 !important; }
.Select-option { color: #e8e0f0 !important; background-color: #181030 !important; }
.Select-option:hover { background-color: #251a45 !important; }
.Select-option.is-selected { background-color: #251a45 !important; color: #e8e0f0 !important; }
.Select.is-open .Select-control { border-color: #4d80c9 !important; }
.Select-value-label { color: #4d80c9 !important; }
.Select--single > .Select-control .Select-value .Select-value-label { color: #4d80c9 !important; }
.Select-control { background-color: #100820 !important; border-color: #251a45 !important; }
.Select-placeholder { color: #8a80a0 !important; }
.has-value.Select--single > .Select-control .Select-value .Select-value-label,
.has-value.is-pseudo-focused.Select--single > .Select-control .Select-value .Select-value-label { color: #4d80c9 !important; }
.dash-debug-menu, ._dash-debug-menu, [class*="debug"] { display: none !important; }
nav a:hover { background-color: #251a45 !important; color: #e8e0f0 !important; }
</style>
</head>
<body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>
'''

COLORS = {
    'bg': '#100820',
    'card': '#181030',
    'card_border': '#251a45',
    'accent': '#4d80c9',
    'accent_hover': '#6a99d8',
    'text': '#e8e0f0',
    'text_muted': '#8a80a0',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'blue1': '#4d80c9',
    'blue2': '#2c5f8a',
    'purple': '#8b5cf6',
    'green': '#10b981',
}

months = sorted(df['date'].dt.to_period('M').unique())
month_options = [{'label': str(m), 'value': str(m)} for m in months]

CARD_STYLE = {
    'backgroundColor': COLORS['card'],
    'border': f'1px solid {COLORS["card_border"]}',
    'borderRadius': '12px',
    'padding': '20px',
    'boxShadow': '0 4px 12px rgba(0,0,0,0.3)',
}

GRAPH_STYLE = {
    'backgroundColor': COLORS['card'],
    'border': f'1px solid {COLORS["card_border"]}',
    'borderRadius': '12px',
    'padding': '15px',
}

def dropdown_style():
    return {
        'backgroundColor': COLORS['bg'],
        'border': f'1px solid {COLORS["card_border"]}',
        'borderRadius': '8px',
        'padding': '4px 8px',
    }

GRAPH_LAYOUT = dict(
    paper_bgcolor=COLORS['card'],
    plot_bgcolor=COLORS['card'],
    font=dict(color=COLORS['text'], size=12),
    margin=dict(l=40, r=20, t=40, b=40),
    xaxis=dict(gridcolor=COLORS['card_border'], zerolinecolor=COLORS['card_border']),
    yaxis=dict(gridcolor=COLORS['card_border'], zerolinecolor=COLORS['card_border']),
)

app.layout = html.Div([
    html.Nav([
        html.Div([
            html.Span('Analytics', style={'fontSize': 20, 'fontWeight': 'bold', 'color': COLORS['accent']}),
            html.Span('Hub', style={'fontSize': 20, 'fontWeight': 'bold', 'color': COLORS['text']}),
        ]),
        html.Div([
            html.A('Дашборд', id='nav-dashboard', href='/', style={
                'color': COLORS['accent'],
                'textDecoration': 'none',
                'fontWeight': 'bold',
                'padding': '8px 16px',
                'borderRadius': '8px',
                'backgroundColor': COLORS['card'],
                'transition': 'all 0.2s',
                'cursor': 'pointer',
            }),
            html.A('Отчет', id='nav-report', href='/report', style={
                'color': COLORS['text_muted'],
                'textDecoration': 'none',
                'padding': '8px 16px',
                'borderRadius': '8px',
                'transition': 'all 0.2s',
                'cursor': 'pointer',
            }),
        ], style={'display': 'flex', 'gap': '8px'}),
    ], style={
        'display': 'flex',
        'justifyContent': 'space-between',
        'alignItems': 'center',
        'padding': '16px 30px',
        'backgroundColor': COLORS['bg'],
        'borderBottom': f'1px solid {COLORS["card_border"]}',
    }),

    html.Div(id='page-content'),

    html.Footer([
        html.Span('2026 Analytics Hub', style={'color': COLORS['text_muted'], 'fontSize': 12}),
    ], style={
        'textAlign': 'center',
        'padding': '20px',
        'marginTop': '40px',
        'borderTop': f'1px solid {COLORS["card_border"]}',
    }),

    dcc.Location(id='url'),
], style={
    'backgroundColor': COLORS['bg'],
    'color': COLORS['text'],
    'minHeight': '100vh',
    'fontFamily': "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
})


def build_kpi_section(data):
    total_sales = data['sales'].sum()
    total_profit = data['profit'].sum()
    avg_sales = data['sales'].mean()
    avg_margin = (data['profit'].sum() / data['sales'].sum() * 100) if data['sales'].sum() > 0 else 0
    records = len(data)

    kpis = [
        {'label': 'Общая выручка', 'value': f'{total_sales:,.0f}', 'color': COLORS['blue1']},
        {'label': 'Общая прибыль', 'value': f'{total_profit:,.0f}', 'color': COLORS['green']},
        {'label': 'Средние продажи', 'value': f'{avg_sales:,.0f}', 'color': COLORS['purple']},
        {'label': 'Маржинальность', 'value': f'{avg_margin:.1f}%', 'color': COLORS['accent']},
        {'label': 'Записей', 'value': str(records), 'color': COLORS['warning']},
    ]

    cards = []
    for kpi in kpis:
        cards.append(html.Div([
            html.Div(kpi['label'], style={
                'fontSize': 12,
                'color': COLORS['text_muted'],
                'textTransform': 'uppercase',
                'letterSpacing': '0.5px',
                'marginBottom': '8px',
            }),
            html.Div(kpi['value'], style={
                'fontSize': 28,
                'fontWeight': '700',
                'color': kpi['color'],
            }),
        ], style={
            'flex': '1',
            'minWidth': '150px',
            'padding': '20px',
            'backgroundColor': COLORS['card'],
            'border': f'1px solid {COLORS["card_border"]}',
            'borderRadius': '12px',
            'textAlign': 'center',
        }))

    return html.Div(cards, style={
        'display': 'flex',
        'gap': '16px',
        'flexWrap': 'wrap',
        'marginBottom': '24px',
    })


def build_filter_section():
    return html.Div([
        html.Div([
            html.Label('Период', style={'color': COLORS['text_muted'], 'fontSize': 12, 'marginBottom': '4px', 'display': 'block'}),
            html.Div(dcc.Dropdown(
                id='month-filter',
                options=[{'label': 'Все', 'value': 'all'}] + month_options,
                value='all',
                clearable=False,
            ), style={**dropdown_style()})
        ], style={'flex': '1'}),

        html.Div([
            html.Label('Категория', style={'color': COLORS['text_muted'], 'fontSize': 12, 'marginBottom': '4px', 'display': 'block'}),
            html.Div(dcc.Dropdown(
                id='category-filter',
                options=[{'label': c, 'value': c} for c in ['Все'] + sorted(df['category'].unique())],
                value='Все',
                clearable=False,
            ), style={**dropdown_style()})
        ], style={'flex': '1'}),

        html.Div([
            html.Label('Регион', style={'color': COLORS['text_muted'], 'fontSize': 12, 'marginBottom': '4px', 'display': 'block'}),
            html.Div(dcc.Dropdown(
                id='region-filter',
                options=[{'label': r, 'value': r} for r in ['Все'] + sorted(df['region'].unique())],
                value='Все',
                clearable=False,
            ), style={**dropdown_style()})
        ], style={'flex': '1'}),
    ], style={
        'display': 'flex',
        'gap': '16px',
        'padding': '20px',
        'backgroundColor': COLORS['card'],
        'border': f'1px solid {COLORS["card_border"]}',
        'borderRadius': '12px',
        'marginBottom': '24px',
    })


def build_dashboard_page():
    return html.Div([
        html.Div([
            html.H1('Дашборд продаж', style={
                'fontSize': 28,
                'fontWeight': '700',
                'color': COLORS['text'],
                'margin': '24px 0 8px 0',
            }),
            html.P('Интерактивная аналитика данных за 2024 год', style={
                'color': COLORS['text_muted'],
                'fontSize': 14,
                'margin': '0 0 24px 0',
            }),
        ]),

        build_filter_section(),
        html.Div(id='kpi-container'),

        html.Div([
            html.Div([
                html.H3('Динамика выручки', style={
                    'color': COLORS['text'],
                    'fontSize': 16,
                    'fontWeight': '600',
                    'margin': '0 0 12px 0',
                }),
                dcc.Graph(id='line-chart', config={'displayModeBar': False})
            ], style={**GRAPH_STYLE, 'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginRight': '4%'}),

            html.Div([
                html.H3('Продажи по категориям', style={
                    'color': COLORS['text'],
                    'fontSize': 16,
                    'fontWeight': '600',
                    'margin': '0 0 12px 0',
                }),
                dcc.Graph(id='bar-chart', config={'displayModeBar': False})
            ], style={**GRAPH_STYLE, 'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
        ], style={'marginBottom': '24px'}),

        html.Div([
            html.Div([
                html.H3('Доля по регионам', style={
                    'color': COLORS['text'],
                    'fontSize': 16,
                    'fontWeight': '600',
                    'margin': '0 0 12px 0',
                }),
                dcc.Graph(id='pie-chart', config={'displayModeBar': False})
            ], style={**GRAPH_STYLE, 'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginRight': '4%'}),

            html.Div([
                html.H3('Выручка vs Прибыль', style={
                    'color': COLORS['text'],
                    'fontSize': 16,
                    'fontWeight': '600',
                    'margin': '0 0 12px 0',
                }),
                dcc.Graph(id='grouped-bar-chart', config={'displayModeBar': False})
            ], style={**GRAPH_STYLE, 'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
        ], style={'marginBottom': '24px'}),

        html.Div([
            html.H3('Детальные данные', style={
                'color': COLORS['text'],
                'fontSize': 16,
                'fontWeight': '600',
                'margin': '0 0 12px 0',
            }),
            html.Div(id='data-table')
        ], style={**GRAPH_STYLE}),
    ])


def build_report_page():
    return html.Div([
        html.Div([
            html.H1('Аналитический отчет', style={
                'fontSize': 28,
                'fontWeight': '700',
                'color': COLORS['text'],
                'margin': '24px 0 8px 0',
            }),
            html.P('Итоги анализа данных за 2024 год', style={
                'color': COLORS['text_muted'],
                'fontSize': 14,
                'margin': '0 0 24px 0',
            }),
        ]),

        html.Div([
            html.H3('Ключевые показатели', style={'color': COLORS['accent'], 'marginBottom': '16px'}),
            html.Ul([
                html.Li('Общая выручка: 2 048 648', style={'marginBottom': '8px', 'color': COLORS['text']}),
                html.Li('Общая прибыль: 1 027 684', style={'marginBottom': '8px', 'color': COLORS['text']}),
                html.Li('Маржинальность: ~50%', style={'marginBottom': '8px', 'color': COLORS['text']}),
                html.Li('Записей в выборке: 365', style={'marginBottom': '8px', 'color': COLORS['text']}),
            ], style={'paddingLeft': '20px'}),
        ], style={**CARD_STYLE, 'marginBottom': '20px'}),

        html.Div([
            html.H3('По категориям', style={'color': COLORS['accent'], 'marginBottom': '16px'}),
            html.P('Electronics лидирует по выручке. Clothing показывает стабильные продажи. Food имеет наибольший объем транзакций.',
                   style={'color': COLORS['text'], 'lineHeight': '1.6'}),
        ], style={**CARD_STYLE, 'marginBottom': '20px'}),

        html.Div([
            html.H3('По регионам', style={'color': COLORS['accent'], 'marginBottom': '16px'}),
            html.P('West и South являются лидерами по объему продаж. East и North демонстрируют стабильную прибыль.',
                   style={'color': COLORS['text'], 'lineHeight': '1.6'}),
        ], style={**CARD_STYLE, 'marginBottom': '20px'}),

        html.Div([
            html.H3('Динамика', style={'color': COLORS['accent'], 'marginBottom': '16px'}),
            html.P('Данные равномерны по месяцам без выраженных сезонных пиков. Прибыль стабильно коррелирует с выручкой.',
                   style={'color': COLORS['text'], 'lineHeight': '1.6'}),
        ], style={**CARD_STYLE}),
    ])


@app.callback(Output('page-content', 'children'), Input('url', 'pathname'))
def render_page(pathname):
    if pathname == '/report':
        return build_report_page()
    return build_dashboard_page()


def get_filtered_data(month, category, region):
    data = df.copy()
    if month != 'all':
        data = data[data['date'].dt.to_period('M') == month]
    if category != 'Все':
        data = data[data['category'] == category]
    if region != 'Все':
        data = data[data['region'] == region]
    return data


@app.callback(
    [Output('kpi-container', 'children'),
     Output('line-chart', 'figure'),
     Output('bar-chart', 'figure'),
     Output('pie-chart', 'figure'),
     Output('grouped-bar-chart', 'figure'),
     Output('data-table', 'children')],
    [Input('month-filter', 'value'),
     Input('category-filter', 'value'),
     Input('region-filter', 'value')]
)
def update_dashboard(month, category, region):
    data = get_filtered_data(month, category, region)

    kpi_section = build_kpi_section(data)

    daily = data.groupby('date').agg({'sales': 'sum', 'profit': 'sum'}).reset_index()
    line_fig = go.Figure()
    line_fig.add_trace(go.Scatter(x=daily['date'], y=daily['sales'], mode='lines+markers',
                                  name='Выручка', line=dict(color=COLORS['blue1'], width=2),
                                  marker=dict(size=4)))
    line_fig.add_trace(go.Scatter(x=daily['date'], y=daily['profit'], mode='lines+markers',
                                  name='Прибыль', line=dict(color=COLORS['green'], width=2),
                                  marker=dict(size=4)))
    line_fig.update_layout(**GRAPH_LAYOUT, title=None, legend=dict(orientation='h', y=1.1))

    cat_sales = data.groupby('category')['sales'].sum().reset_index()
    bar_fig = px.bar(cat_sales, x='category', y='sales', title=None,
                     color_discrete_sequence=[COLORS['blue1'], COLORS['purple'], COLORS['green']])
    bar_fig.update_layout(**GRAPH_LAYOUT)

    region_sales = data.groupby('region')['sales'].sum().reset_index()
    pie_fig = px.pie(region_sales, values='sales', names='region', title=None,
                     color_discrete_sequence=[COLORS['blue1'], COLORS['purple'], COLORS['green'], COLORS['warning']])
    pie_fig.update_layout(**GRAPH_LAYOUT)

    region_comp = data.groupby('region').agg({'sales': 'sum', 'profit': 'sum'}).reset_index()
    grouped_fig = go.Figure()
    grouped_fig.add_trace(go.Bar(x=region_comp['region'], y=region_comp['sales'],
                                 name='Выручка', marker_color=COLORS['blue1']))
    grouped_fig.add_trace(go.Bar(x=region_comp['region'], y=region_comp['profit'],
                                 name='Прибыль', marker_color=COLORS['green']))
    grouped_fig.update_layout(**GRAPH_LAYOUT, barmode='group')

    table = dash_table.DataTable(
        data=data.head(50).to_dict('records'),
        columns=[
            {'name': 'Дата', 'id': 'date', 'type': 'datetime'},
            {'name': 'Категория', 'id': 'category'},
            {'name': 'Регион', 'id': 'region'},
            {'name': 'Выручка', 'id': 'sales', 'type': 'numeric'},
            {'name': 'Прибыль', 'id': 'profit', 'type': 'numeric'},
        ],
        style_table={'overflowX': 'auto'},
        style_cell={
            'backgroundColor': COLORS['card'],
            'color': COLORS['text'],
            'border': f'1px solid {COLORS["card_border"]}',
            'padding': '10px',
            'fontSize': 12,
        },
        style_header={
            'backgroundColor': COLORS['bg'],
            'fontWeight': 'bold',
            'color': COLORS['accent'],
        },
        style_data_conditional=[{
            'if': {'row_index': 'odd'},
            'backgroundColor': COLORS['card_border'],
        }],
    )

    return kpi_section, line_fig, bar_fig, pie_fig, grouped_fig, table


if __name__ == '__main__':
    app.run(debug=False)
