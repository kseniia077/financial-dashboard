import dash
from dash import dcc, html, Input, Output, State, dash_table
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import base64
import io
import dash_bootstrap_components as dbc

# Инициализация приложения
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Финансовый дашборд"
server = app.server

# Макет приложения
app.layout = dbc.Container([
    # Заголовок
    dbc.Row([
        dbc.Col([
            html.H1("📊 Финансовый аналитический дашборд", className="text-center my-4"),
            html.P("Интерактивная визуализация финансовых данных", className="text-center text-muted")
        ])
    ]),
    
    # Загрузка файла
    dbc.Row([
        dbc.Col([
            dcc.Upload(
                id='upload-data',
                children=html.Div([
                    'Перетащите или ',
                    html.A('выберите CSV файл')
                ]),
                style={
                    'width': '100%',
                    'height': '60px',
                    'lineHeight': '60px',
                    'borderWidth': '1px',
                    'borderStyle': 'dashed',
                    'borderRadius': '5px',
                    'textAlign': 'center',
                    'margin': '10px'
                },
                multiple=False
            ),
        ], width=12)
    ]),
    
    # Фильтры и управление
    dbc.Row([
        dbc.Col([
            html.Label("Выберите период:", className="mt-3"),
            dcc.Dropdown(
                id='period-selector',
                options=[
                    {'label': 'Месяц', 'value': 'M'},
                    {'label': 'Квартал', 'value': 'Q'},
                    {'label': 'Год', 'value': 'Y'}
                ],
                value='M',
                clearable=False
            )
        ], width=3),
        
        dbc.Col([
            html.Label("Диапазон дат:", className="mt-3"),
            dcc.DatePickerRange(
                id='date-range',
                start_date=datetime.now() - timedelta(days=365),
                end_date=datetime.now(),
                display_format='YYYY-MM-DD'
            )
        ], width=5),
        
        dbc.Col([
            html.Label("Категории расходов:", className="mt-3"),
            dcc.Dropdown(
                id='category-selector',
                multi=True,
                placeholder="Все категории"
            )
        ], width=4)
    ], className="my-4"),
    
    # Индикаторы (KPI)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Прибыль", className="card-title"),
                    html.H2(id="profit-indicator", className="card-text text-success")
                ])
            ])
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Выручка", className="card-title"),
                    html.H2(id="revenue-indicator", className="card-text text-primary")
                ])
            ])
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Расходы", className="card-title"),
                    html.H2(id="expenses-indicator", className="card-text text-danger")
                ])
            ])
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Рентабельность", className="card-title"),
                    html.H2(id="margin-indicator", className="card-text text-info")
                ])
            ])
        ], width=3)
    ], className="my-4"),
    
    # Графики - первая строка
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📈 Динамика доходов и расходов"),
                dbc.CardBody([
                    dcc.Graph(id='time-series-chart')
                ])
            ])
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("🥧 Структура расходов"),
                dbc.CardBody([
                    dcc.Graph(id='pie-chart')
                ])
            ])
        ], width=6)
    ], className="my-4"),
    
    # Графики - вторая строка
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📊 Распределение прибыли"),
                dbc.CardBody([
                    dcc.Graph(id='histogram-chart')
                ])
            ])
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("🔗 Корреляционный анализ"),
                dbc.CardBody([
                    dcc.Graph(id='scatter-plot')
                ])
            ])
        ], width=6)
    ], className="my-4"),
    
    # Таблица
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📋 Ключевые финансовые показатели"),
                dbc.CardBody([
                    dash_table.DataTable(
                        id='financial-table',
                        page_size=10,
                        style_table={'overflowX': 'auto'},
                        style_cell={
                            'textAlign': 'left',
                            'padding': '10px'
                        }
                    )
                ])
            ])
        ], width=12)
    ], className="my-4"),
    
    # Скрытый div для хранения данных
    dcc.Store(id='stored-data')
], fluid=True)

# Callback для загрузки файла
@app.callback(
    Output('stored-data', 'data'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename')
)
def upload_file(contents, filename):
    if contents is None:
        return None
    
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    try:
        if 'csv' in filename:
            df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        elif 'xls' in filename:
            df = pd.read_excel(io.BytesIO(decoded))
        else:
            return None
        
        # Предобработка данных
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        return df.to_json(date_format='iso', orient='split')
    except Exception as e:
        print(e)
        return None

# Callback для обновления всех компонентов
@app.callback(
    [Output('time-series-chart', 'figure'),
     Output('pie-chart', 'figure'),
     Output('histogram-chart', 'figure'),
     Output('scatter-plot', 'figure'),
     Output('financial-table', 'data'),
     Output('financial-table', 'columns'),
     Output('profit-indicator', 'children'),
     Output('revenue-indicator', 'children'),
     Output('expenses-indicator', 'children'),
     Output('margin-indicator', 'children'),
     Output('category-selector', 'options')],
    [Input('stored-data', 'data'),
     Input('period-selector', 'value'),
     Input('date-range', 'start_date'),
     Input('date-range', 'end_date'),
     Input('category-selector', 'value')]
)
def update_dashboard(json_data, period, start_date, end_date, selected_categories):
    if json_data is None:
        # Возвращаем пустые графики
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title="Загрузите данные для отображения",
            xaxis_title="",
            yaxis_title=""
        )
        empty_data = []
        empty_columns = []
        empty_kpi = "—"
        empty_options = []
        
        return [empty_fig] * 4 + [empty_data, empty_columns] + [empty_kpi] * 4 + [empty_options]
    
    # Загрузка данных
    df = pd.read_json(io.StringIO(json_data), orient='split')
    
    # Фильтрация по дате
    if 'date' in df.columns:
        mask = (df['date'] >= start_date) & (df['date'] <= end_date)
        df = df.loc[mask]
    
    # Фильтрация по категориям
    if selected_categories and 'category' in df.columns:
        df = df[df['category'].isin(selected_categories)]
    
    # Агрегация по периоду
    if 'date' in df.columns:
        df_period = df.copy()
        df_period['period'] = df_period['date'].dt.to_period(period)
        df_agg = df_period.groupby('period').agg({
            'revenue': 'sum',
            'expenses': 'sum',
            'profit': 'sum'
        }).reset_index()
        df_agg['period'] = df_agg['period'].astype(str)
    else:
        df_agg = df
    
    # 1. Линейный график
    time_fig = go.Figure()
    if 'revenue' in df_agg.columns:
        time_fig.add_trace(go.Scatter(
            x=df_agg['period'] if 'period' in df_agg.columns else df_agg.index,
            y=df_agg['revenue'],
            mode='lines+markers',
            name='Доходы',
            line=dict(color='green', width=2)
        ))
    if 'expenses' in df_agg.columns:
        time_fig.add_trace(go.Scatter(
            x=df_agg['period'] if 'period' in df_agg.columns else df_agg.index,
            y=df_agg['expenses'],
            mode='lines+markers',
            name='Расходы',
            line=dict(color='red', width=2)
        ))
    
    time_fig.update_layout(
        title="Динамика доходов и расходов",
        xaxis_title="Период",
        yaxis_title="Сумма",
        hovermode='x unified'
    )
    
    # 2. Круговая диаграмма
    if 'category' in df.columns and 'expenses' in df.columns:
        category_expenses = df.groupby('category')['expenses'].sum().reset_index()
        pie_fig = px.pie(
            category_expenses,
            values='expenses',
            names='category',
            title="Структура расходов по категориям"
        )
    else:
        pie_fig = go.Figure()
        pie_fig.update_layout(title="Нет данных по категориям расходов")
    
    # 3. Гистограмма
    if 'profit' in df.columns:
        hist_fig = px.histogram(
            df,
            x='profit',
            nbins=20,
            title="Распределение прибыли",
            labels={'profit': 'Прибыль'},
            color_discrete_sequence=['blue']
        )
    else:
        hist_fig = go.Figure()
        hist_fig.update_layout(title="Нет данных по прибыли")
    
    # 4. Scatter plot
    if 'revenue' in df.columns and 'profit' in df.columns:
        scatter_fig = px.scatter(
            df,
            x='revenue',
            y='profit',
            title="Корреляция: Выручка vs Прибыль",
            trendline="ols",
            labels={'revenue': 'Выручка', 'profit': 'Прибыль'}
        )
    else:
        scatter_fig = go.Figure()
        scatter_fig.update_layout(title="Недостаточно данных для анализа корреляции")
    
    # 5. Таблица
    if not df_agg.empty:
        table_data = df_agg.to_dict('records')
        table_columns = [{"name": i, "id": i} for i in df_agg.columns]
    else:
        table_data = []
        table_columns = []
    
    # 6. KPI индикаторы
    profit = df['profit'].sum() if 'profit' in df.columns else 0
    revenue = df['revenue'].sum() if 'revenue' in df.columns else 0
    expenses = df['expenses'].sum() if 'expenses' in df.columns else 0
    margin = (profit / revenue * 100) if revenue > 0 else 0
    
    # 7. Опции для выбора категорий
    if 'category' in df.columns:
        categories = [{'label': cat, 'value': cat} for cat in df['category'].unique()]
    else:
        categories = []
    
    return [
        time_fig,
        pie_fig,
        hist_fig,
        scatter_fig,
        table_data,
        table_columns,
        f"${profit:,.0f}",
        f"${revenue:,.0f}",
        f"${expenses:,.0f}",
        f"{margin:.1f}%",
        categories
    ]

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)