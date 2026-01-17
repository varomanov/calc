from dash import Dash, html, dcc, callback, Input, Output, State, ctx, no_update, ALL
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import models
import pandas as pd

app = Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.JOURNAL,
        dbc.icons.BOOTSTRAP
    ]
)


def fill_table():
    return [
        html.Tr([
            html.Td(row['type_name']),
            html.Td(f"{row['bonus_pct']:,.1%}"),
            html.Td(f"{row['plan']:,.2f}"),
            html.Td(f"{row['fact']:,.2f}"),
            html.Td(f"{row['fact_pct']:,.1%}"),
            html.Td(
                dcc.Input(
                    type='number',
                    value=row['fact_user_input'],
                    id={'type': 'value_user', 'index': row['row_id']},
                    className='p-0 m-0 border-0 text-end',
                    style={'width': '100%'}
                ), className='m-0 p-0',
            ),
            html.Td(
                children=f"{row['fact_user_input'] / row['plan']:,.1%}" if row['fact_user_input'] else ''
            ),
            html.Td(
                children=f"{row['fact_user_input'] / (1 if row['bonus_pct'] == 0 else row['bonus_pct']):,.2f}" if row['fact_user_input'] else ''
            ),
        ], style={'backgroundColor': f"{'#ecfbff' if row['row_id'] < 4 else '#f1efee'}"}) for row in models.select_all()]


app.layout = dbc.Container([
    dcc.Store(id='__value', data={}),
    html.H3("КАЛЬКУЛЯТОР БОНУСА ДЛЯ МЕДИЦИНСКОГО ПРЕДСТАВИТЕЛЯ", className='fs-4 text-center text-light p-2 bg-primary'),
    dbc.Row([
        dbc.Col([
            html.P('Последнее обновление Продажи:    Март 1998'),
            html.P('Последнее обновление Активность: 10.02.1998'),
        ], class_name='text-start'),
        dbc.Col([
            html.P('Выберите период премирования:', style={'color': 'orangered', 'fontWeight': 'bold'}, className='m-0'),
            dbc.Select(options=['Q1-1998'], value='Q1-1998')
        ], class_name='text-center', width=3),
        dbc.Col([
            html.P('Внесите сумму целевого бонуса:', style={'color': 'orangered', 'fontWeight': 'bold'}, className='m-0'),
            dbc.Input(id='target_bonus', type='number')
        ], class_name='text-center', width=4),
    ]),
    html.Table([
        html.Thead([
            html.Tr([
                html.Th('Данные бонусной схемы', colSpan=2),
                html.Th('Фактические данные', colSpan=3),
                html.Th('Прогнозные данные', colSpan=3),
            ]),
            html.Tr([
                html.Th('Подцель'),
                html.Th('% бонуса'),
                html.Th('Колич. цель'),
                html.Th('Достижение'),
                html.Th('% достижения'),
                html.Th(['Внесите прогноз', html.Br(), html.Small('(заполнять эту колонку!)', style={
                        'color': 'blue', 'fontSize': '13px'})], style={'color': 'orangered'}),
                html.Th('% достижения'),
                html.Th('Бонус прогнозируемый')
            ]),
        ]),
        html.Tbody(fill_table(), id='table_body')
    ], className='my_table'),
    dbc.Row([
        dbc.Col(html.Div(dcc.Graph(id='chart-1')), width=6),
        dbc.Col(html.Div(dcc.Graph(id='chart-2')), width=3),
        dbc.Col(html.Div(dcc.Graph(id='chart-3')), width=3),
    ])
], fluid=True, style={'height': '100dvh'})


@callback(
    Output('table_body', 'children'),
    Input({'type': 'value_user', 'index': ALL}, 'value'),
)
def update_table(value):
    if isinstance(ctx.triggered_id, dict):
        inp_type = ctx.triggered_id['type']
        inp_idx = ctx.triggered_id['index']
        if models.update_row(inp_idx, value[inp_idx-1]):
            return fill_table()

    return no_update


@callback(
    Output('chart-1', 'figure'),
    Output('chart-2', 'figure'),
    Output('chart-3', 'figure'),
    Input('__value', 'data')
)
def update_chart(data):
    data1 = pd.DataFrame(models.get_by_prod())
    data1 = data1.melt(
        id_vars='prod',var_name='type',
        value_vars=['result', 'to_go']
    )

    fig1 = px.bar(
        data_frame=data1,
        x='value',
        y='prod',
        color='type',
        orientation='h',
        barmode='stack'
    )

    fig1.update_layout(barnorm='percent')

    fig1.update_traces(
        texttemplate='%{x:.0f}',
        textposition='inside',
        insidetextanchor='middle',
        cliponaxis=False
    )
    # ---------------
    fig2 = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=98,
            number={
                "suffix": "%",
                "font": {"size": 36, "color": "orange"}
            },
            title={
                "text": "<span style='font-size:14px'><b>Активность</b><br>суммарный % достижения, прогноз</span>"
            },
            gauge={
                "axis": {"range": [0, 110]},
                "bar": {"color": "darkred"},
                "steps": [
                    {"range": [0, 40], "color": "#ff9f66"},
                    {"range": [40, 60], "color": "#ffb366"},
                    {"range": [60, 80], "color": "#ffd966"},
                    {"range": [80, 90], "color": "#fff2a8"},
                    {"range": [90, 110], "color": "#9acd32"},
                ],
                "threshold": {
                    "line": {"color": "darkred", "width": 4},
                    "thickness": 0.75,
                    "value": 98
                }
            }
        )
    )

    fig2.update_layout(
        height=450,
        margin=dict(t=80, b=30, l=30, r=30)
    )    

   # ---------------
    fig3 = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=216000,
            number={
                "suffix": "💲",
                "font": {"size": 36, "color": "orange"}
            },
            title={
                "text": "<span style='font-size:14px'><b>Бонус прогнозируемый</span>"
            },
            gauge={
                "axis": {"range": [0, 250000]},
                "bar": {"color": "darkred"},
                "steps": [
                    {"range": [0, 80000], "color": "#ff9f66"},
                    {"range": [80000, 150000], "color": "#ffb366"},
                    {"range": [150000, 190_000], "color": "#ffd966"},
                    {"range": [190_000, 200000], "color": "#fff2a8"},
                    {"range": [200000, 250000], "color": "#9acd32"},
                ],
                "threshold": {
                    "line": {"color": "darkred", "width": 4},
                    "thickness": 0.75,
                    "value": 216000
                }
            }
        )
    )

    fig3.update_layout(
        height=450,
        margin=dict(t=80, b=30, l=30, r=30)
    )
    return fig1, fig2, fig3


if __name__ == '__main__':
    # app.run(debug=True)
    app.run(port=8050, host='0.0.0.0')
