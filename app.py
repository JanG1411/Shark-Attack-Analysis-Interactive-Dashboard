from jbi100_app.main import app
import pandas as pd
from dash import html, dcc, ctx
import plotly.express as px
import plotly.io as pio
from dash.dependencies import Input, Output
import matplotlib.pyplot as plt
import numpy as np
import matplotlib

matplotlib.use('Agg')
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from matplotlib.colors import Normalize, ListedColormap
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.image as mpimg
from collections import Counter
from PIL import Image
import base64
from io import BytesIO
import calendar
import plotly.graph_objects as go

# public access toke for the heatmap
px.set_mapbox_access_token('pk.eyJ1IjoiamFuZ3ZpcyIsImEiOiJjbTQycWt2MjMwM2lxMmlyMXR0azNvaG96In0.dT5pfi4jMlxtvvF1i7kuGQ')
# Load the data
df_Shark = pd.read_excel("Cleaned_AUS_Sharks_Data.xlsx")

# Comptute decades for slider
df_Shark['Decade'] = df_Shark['Incident.year'] // 10 * 10
decades = sorted(set(df_Shark['Decade']))

# Fill NA's with unknown
df_Shark = df_Shark.fillna("unknown")

# Fatal Non-Fatal mapping
fatal_nonfatal_mapping = {
    'injured': 'non-fatal',
    'uninjured': 'non-fatal',
    'Injured': 'non-fatal',
    'injury': 'non-fatal'
}
df_Shark['Fatal/nonfatal'] = df_Shark['Victim.injury'].replace(fatal_nonfatal_mapping)

# Preparing dataset for legends

site = {'island open ocean': 'island', 'estuary/harbour': 'harbour', 'ocean/pelagic': 'ocean',
        'Coastal': 'coastal', 'Ocean/pelagic': 'ocean', 'other: fish farm': 'harbour'}
df_Shark.replace({'Site.category': site}, inplace=True)

# options for legend select
legend_options = {
    'Fatal/nonfatal': 'Fatal/Non-fatal',
    'Provoked/unprovoked': 'Provoked/Unprovoked',
    'State': 'State',
    'Shark.common.name': 'Shark Species',
    'Victim.activity': 'Victim Activity',
    'Site.category': 'Site Category'
}
# Scatter map of australia
fig = px.scatter_mapbox(
    df_Shark,
    lat="Latitude",
    lon="Longitude",
    hover_name="State",
    hover_data={
        "Incident.year": True,
        "Provoked/unprovoked": True,
        "Victim.injury": True,
        "Shark.common.name": True,
        "Victim.activity": True,
        "Victim.age": True,
        "Latitude": False,
        "Longitude": False,
        "Injury.location": True
    },
    color_discrete_sequence=["#4A90E2"],
    size_max=100,
    zoom=1,  # Initial zoom
    mapbox_style="light"
)
fig.update_layout(
    margin={"r": 0, "t": 0, "l": 0, "b": 0}  # Remove margins
)

# Layout of the dash app
app.layout = html.Div([
    # Title of the app
    html.Div(
        children=[
            # Title: BiteWatch with Shark Theme Style
            html.H1(
                "BiteWatch!",
                style={
                    'font-family': 'Arial, sans-serif',  # Bold font for modern look
                    'font-size': '50px',  # Large title size
                    'font-weight': 'bold',  # Bold for strong presence
                    'color': '#FFFFFF',  # Ocean deep blue 003366
                    'text-shadow': '3px 3px 12px rgba(0, 0, 0, 0.5)',  # Depth effect (mimicking underwater light)
                    'letter-spacing': '2px',  # Slight spacing for clarity
                    'text-transform': 'uppercase',  # Uppercase letters for strength
                    'position': 'relative',  # Ensure relative positioning for any additional elements
                    'display': 'inline-block',
                    'margin': '5px 0',  # Margin to add some spacing around the title
                }
            ),
            # Optional: Underline or wave effect using CSS for extra emphasis (optional)
            html.Div(
                children="",
                style={
                    'width': '100%',
                    'height': '5px',
                    'background': 'linear-gradient(to right, #003366, #006699, #003366)',  # Ocean wave-like underline
                    'margin-top': '10px',
                    'border-radius': '5px',  # Smooth the edges of the underline
                }
            ),
        ],
        style={
            'background': '#000080',
            'text-align': 'center',  # Center-align title
            'padding': '5px',  # Padding around the title for spacing
            'border-radius': '15px',  # Rounded corners for smooth effect
            'box-shadow': '0 4px 8px rgba(0, 0, 0, 0.2)',  # Subtle shadow for depth
        }
    ),
    # Parent div
    html.Div([
        # Left side (left subdiv)
        html.Div([
            html.Div([dcc.RadioItems(
                id='case-selector',
                options=[
                    {'label': 'Multi Case', 'value': 'multi'},
                    {'label': 'Single Case', 'value': 'single'},
                ],
                value='multi',
                inline=True,
                style={
                    'display': 'flex',
                    'align-items': 'center',
                    'justify-content': 'center',
                    'font-family': 'Arial, sans-serif',  # Bold font for strength
                    'color': '#003366',  # Dark ocean color for text
                    'font-size': '15px',  # Larger font size for readability
                    'border': '2px solid #006699',  # Border to make items stand out
                    'border-radius': '5px',  # Rounded corners for a smooth look
                    'background-color': '#99CCFF',  # Soft light blue for background
                    'padding': '10px 20px',  # Padding for spacing
                    'font-weight': 'bold',
                    'font-size': '19px',
                    'width': '50%'
                },
                labelStyle={
                    'margin': '0 15px',  # Horizontal space between radio items
                    'cursor': 'pointer',  # Pointer cursor for better interactivity
                })],
                style={
                    'display': 'flex',
                    'align-items': 'center',
                    'justify-content': 'center'
                }
            ),
            html.Div([html.H2('Filters  ', style={'textAlign': 'center', 'border': '2px solid #006699',
                                                  'border-radius': '5px',
                                                  'background-color': '#99CCFF',
                                                  'width': '100%'}),
                      html.Label('Refresh page to reset filters', style={'textAlign': 'center'})],
                     style={'display': 'flex',
                            'flex-direction': 'column',
                            'align-items': 'center',
                            'justify-content': 'center',
                            # 'height': '100%'.
                            'margin': '20px'}),
            # filter for all, unprovoked, provoked
            dcc.RadioItems(id='provoked/unprovoked-radio',
                           options=['all', 'unprovoked', 'provoked'], value='all', inline=True,
                           style={'margin': '20px', 'font-weight': 'bold', 'display': 'flex',
                                  'justify-content': 'center', 'align-items': 'center'},
                           labelStyle={'margin-right': '20px',
                                       'display': 'inline-block'}),
            # Div for 'filter' charts
            html.Div([
                html.Div([
                    html.Figcaption('Click fatal/non-fatal:',
                                    style={'textAlign': 'center', 'font-weight': 'bold', 'margin-bottom': '5px'}),
                    dcc.Graph(id='fatal/nonfatal-bar',
                              style={'width': '100%', 'height': '50%', 'vertical-align': 'top'})
                ],
                    style={'width': '50%',
                           'height': '100%',
                           'display': 'inline-block',
                           'vertical-align': 'top',
                           'padding': '1%',
                           'box-sizing': 'border-box'}),
                html.Div([
                    html.Figcaption('Select states:',
                                    style={'textAlign': 'center', 'font-weight': 'bold', 'margin-bottom': '5px'}),
                    dcc.Graph(id='state-bar', style={'width': '100%', 'height': '100%'})
                ],
                    style={'width': '50%',
                           'height': '100%',
                           'display': 'inline-block',
                           'vertical-align': 'top',
                           'padding': '1%',
                           'box-sizing': 'border-box'}),
            ]),
        ],
            # Style for the left side subdiv
            style={"textAlign": "left",
                   "marginBottom": "20px",
                   "display": "inline-block",
                   "width": "40%",
                   'height': '100%'
                   }),
        # Right side (subdiv)
        html.Div([
            html.H3(id='total-count', children=[f'Showing {len(df_Shark)} out of {len(df_Shark)} shark attacks'],
                    style={
                        'font-family': 'Arial, sans-serif',
                        'font-size': '22px',
                        'font-weight': 'bold',
                        'color': '#003366',
                        'margin': '10px',
                        'padding': '0px'}),
            html.Br(),
            # select legend for the map
            html.Figcaption('Select map legend: ',
                            style={'textAlign': 'center', 'font-weight': 'bold', 'width': '25%'}),
            dcc.Dropdown(id='legend-dropdown', options=legend_options, value='Fatal/nonfatal',
                         style={'width': '50%', 'margin': '5px'}),
            # Tabs to hold heat and scatter map
            dcc.Tabs(
                id='map-tabs',
                value='scatter',
                children=[
                    dcc.Tab(label='Scatterplot', value='scatter',
                            style={
                                'padding': '15px',
                                'fontWeight': 'bold',
                                'color': '#ffffff',
                                'backgroundColor': '#000080',
                                'border': '2px solid #000000',
                                'borderRadius': '10px 10px 0 0',
                            },
                            selected_style={
                                'backgroundColor': '#99CCFF',
                                'color': '#ffffff',
                                'border': '2px solid #000000',
                                'padding': '15px',
                                'fontWeight': 'bold',
                                'borderRadius': '10px 10px 0 0',
                            }
                            ),
                    dcc.Tab(label='Heatmap', value='heatmap',
                            style={
                                'padding': '15px',
                                'fontWeight': 'bold',
                                'color': '#ffffff',
                                'backgroundColor': '#000080',
                                'border': '2px solid #000000',
                                'borderRadius': '10px 10px 0 0',
                            },
                            selected_style={
                                'backgroundColor': '#99CCFF',
                                'color': '#ffffff',
                                'border': '2px solid #000000',
                                'padding': '15px',
                                'fontWeight': 'bold',
                                'borderRadius': '10px 10px 0 0',
                            }
                            ),
                ],
                style={
                    "fontSize": "16px",
                    "padding": "0px",
                },
            ),
            # Shark map of australia
            dcc.Graph(id="shark-map", figure=fig, style={"width": "100%", "height": "400px"}),
            # Label for the range slider
            html.Figcaption("Select Decade Range:", style={"textAlign": "center", "color": "#001F3F",
                                                           "fontFamily": 'Arial, sans-serif', "fontWeight": "bold",
                                                           'margin-top': '10px'}),
            # Interactive rangle Slider for decades
            dcc.RangeSlider(
                id='decade-range-slider',
                min=int(min(decades)),
                max=int(max(decades)),
                step=10,
                marks={
                    int(decade): {
                        'label': f"{decade}'s",
                        'style': {
                            'transform': 'rotate(-45deg) translateX(-50%)',
                            'transform-origin': 'center left',
                            'white-space': 'nowrap',
                            'padding-top': '20px',
                            'display': 'inline-block'

                        }
                    } for decade in decades
                },
                value=[int(min(decades)), int(max(decades))],
                tooltip={"placement": "top", "always_visible": True},
                verticalHeight=70),
        ],
            # Style for the right side subdiv!
            style={
                "width": "60%",
                'height': '100%',
                "display": "inline-block",
                "vertical-align": "top",
                "marging": "0",
                "padding": "0"}),
        # Style for the whole div of left and right combined
    ], style={"height": "auto",
              "padding": "20px",
              'display': 'flex',
              'flexWrap': 'wrap',
              'alignItems': 'stretch'}),

    # Container for the dynamic content (Single/Multi case)
    html.Div(id="dynamic-content",
             style={"marginTop": "20px", "textAlign": "center", "border": "1px solid black", "padding": "20px",
                    "borderRadius": "10px"})

],
    # Style for the whole app layout
    style={
        "backgroundColor": "#D6E4EB",
        "padding": "20px",
        "height": "100vh",
        "overflow": "auto", }
)


# Click-on switching between heatmap and scatter plot, hover over data feature
@app.callback(
    Output('shark-map', 'figure'),
    Output('total-count', 'children'),
    [Input('map-tabs', 'value'),
     Input('decade-range-slider', 'value'),
     Input('fatal/nonfatal-bar', 'clickData'),
     Input('legend-dropdown', 'value'),
     Input('provoked/unprovoked-radio', 'value'),
     Input('state-bar', 'selectedData'),
     Input('month-bar-chart', 'clickData')]
)
def update_map(selected_tab, selected_range, fnfClick, legend, pupVal, stateSelect, month_click):
    df = df_Shark.copy()

    # apply filters
    if range:
        start_decade, end_decade = selected_range
        df = df_Shark[(df_Shark['Decade'] >= start_decade) & (df_Shark['Decade'] <= end_decade)]

    if pupVal:
        if pupVal != 'all':
            df = df[df['Provoked/unprovoked'] == pupVal]

    if fnfClick:
        category = fnfClick['points'][0]['x']
        df = df[df['Fatal/nonfatal'] == category]

    if stateSelect:
        selected_states = [s['y'] for s in stateSelect['points']]
        df = df[df['State'].isin(selected_states)]

    if month_click:  # choocing only required values from decade_df based on the month selected in barchart
        selected_month = month_click['points'][0]['x']
        df = df[df['Incident.month'] == selected_month]

    total_count = html.H3(f'Showing {len(df)} out of {len(df_Shark.copy())} shark attacks',
                          style={
                              'font-family': 'Arial, sans-serif',
                              'font-size': '22px',
                              'font-weight': 'bold',
                              'color': '#003366',
                              'margin': '0px',
                              'padding': '0px'})

    # have special color encodings for provoked/unprovoked
    color_discrete_map = None
    if legend == 'Provoked/unprovoked':
        color_discrete_map = {'provoked': 'orange',
                              'unprovoked': 'blue',
                              'unknown': 'gray'}
    # have special color encodings for fatal/nonfatal
    if legend == 'Fatal/nonfatal':
        color_discrete_map = {'fatal': 'red',
                              'non-fatal': 'green',
                              'unknown': 'gray'}

    if selected_tab == "scatter":
        fig = px.scatter_mapbox(
            df,
            lat="Latitude",
            lon="Longitude",
            hover_name="State",
            hover_data={
                "Victim.gender": False,
                "Provocative.act": False,
                "No.sharks": False,
                "Present.at.time.of.bite": False,
                "Shark.behaviour": False,
                "Injury.severity": False,
                "Victim.age": False,
                "Distance.to.shore.m": False,
                "Air.temperature.°C": False,
                "Water.temperature.°C": False,
                "Incident.year": True,
                "Provoked/unprovoked": True,
                "Victim.injury": True,
                "Shark.common.name": True,
                "Victim.activity": True,
                "Victim.age": True,
                "Latitude": False,
                "Longitude": False,
                "Injury.location": True,
                "Location": True,
                "Site.category": False,
                "Shark.length.m": False,
                "Time.of.incident": False,
                "Shark.scientific.name": False,
                "Incident.month": False,
                "Reference": False


            },
            center={'lat': -25, 'lon': 134},
            color=legend,
            size_max=15,
            zoom=2.8,
            mapbox_style="light",
            color_discrete_map=color_discrete_map
        )

        # legend
        fig.update_layout(
            legend=dict(
                x=0,  # Position legend at the left edge
                y=1,  # Position legend at the top edge
                xanchor="left",
                yanchor="top",
                bgcolor="rgba(255, 255, 255, 0.5)"  # Optional: Semi-transparent white background
            )
        )

        # fill entire space
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))

        return fig, total_count

    elif selected_tab == "heatmap":
        fig = px.density_mapbox(
            df,
            lat="Latitude",
            lon="Longitude",
            hover_data={
                "Victim.gender": False,
                "Provocative.act": False,
                "No.sharks": False,
                "Present.at.time.of.bite": False,
                "Shark.behaviour": False,
                "Injury.severity": False,
                "Victim.age": False,
                "Distance.to.shore.m": False,
                "Air.temperature.°C": False,
                "Water.temperature.°C": False,
                "Incident.year": True,
                "Provoked/unprovoked": True,
                "Victim.injury": True,
                "Shark.common.name": True,
                "Victim.activity": True,
                "Victim.age": True,
                "Latitude": False,
                "Longitude": False,
                "Injury.location": True
            },
            radius=9,
            center=dict(lat=-25.2744, lon=133.7751),
            zoom=3,
            mapbox_style="dark"
        )

        # Update layout to position the color bar (legend)
        fig.update_layout(
            coloraxis_colorbar=dict(
                x=0.9,  # Horizontal position of the color bar (relative to the plot)
                y=0.5,  # Vertical position of the color bar (relative to the plot)
                title=dict(text="Density", font=dict(color='white')),  # Title of the color bar
                tickfont=dict(color="white")
            )
        )
        # fill entire space
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))

        return fig, total_count


# Callback to reset clickData when toggling between cases
@app.callback(
    Output('shark-map', 'clickData'),
    Input('case-selector', 'value')
)
def reset_click_data(case_value):
    # Reset clickData when switching to Single-Case
    if case_value == 'single':
        return None  # Clear clickData


# creating df for creating barchart for months, assigning names to months instead of numbers

df_Shark['Incident.month'] = df_Shark['Incident.month'].apply(lambda x: calendar.month_name[x])
month_counts = df_Shark['Incident.month'].value_counts().reset_index()
month_counts.columns = ['Month', 'Incidents']
month_counts = month_counts.sort_values(by='Month', key=lambda x: x.map(lambda m: list(calendar.month_name).index(m)))

# Map months to seasons
month_to_season = {
    'January': 'Summer', 'February': 'Summer', 'December': 'Summer',
    'March': 'Autumn', 'April': 'Autumn', 'May': 'Autumn',
    'June': 'Winter', 'July': 'Winter', 'August': 'Winter',
    'September': 'Spring', 'October': 'Spring', 'November': 'Spring'
}

# Add a 'Season' column to the DataFrame
month_counts['Season'] = month_counts['Month'].map(month_to_season)
month_counts['Month'] = pd.Categorical(
    month_counts['Month'],
    categories=list(calendar.month_name)[1:],  # Skip empty string at index 0
    ordered=True
)

# Define seasonal colors
seasonal_colors = {
    'Summer': '#ffd100',
    'Autumn': '#bc3908',
    'Winter': '#2c7da0',
    'Spring': '#008000'
}

# creating barchart for months
month_fig = px.bar(
    month_counts,
    x='Month',
    y='Incidents',
    color='Season',
    color_discrete_map=seasonal_colors,
    category_orders={"Month": list(calendar.month_name)[1:]}  # Force month order
)

# updating layout for month barchart
month_fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Number of Incidents",
    legend=dict(
        title="Seasons",  # Update legend title
        yanchor="top",  # Align legend to the top
        y=0.90,  # Add a bit of margin to the top
        xanchor="right",
        x=1.15,
        bgcolor="rgba(255, 255, 255, 0.5)"  # Optional: semi-transparent background
    ),
    margin=dict(l=0, r=0, t=0, b=0),
    # paper_bgcolor='#D6E4EB')
)


# Callback for switiching between the contents of the Single and Multiple Case
@app.callback(
    Output('dynamic-content', 'children'),
    [Input('case-selector', 'value'),
     Input('shark-map', 'clickData')]
)
def update_dynamic_content(case_value, click_data):
    # Check if Single-Case is selected
    if case_value == 'single':
        if click_data:
            # Extract data when clicking on the graph
            point = click_data['points'][0]
            gender = point['customdata'][0]
            p_act = point['customdata'][1]
            num_sharks = point['customdata'][2]
            presence_bite = point['customdata'][3]
            sh_behaviour = point['customdata'][4]
            inj_severity = point['customdata'][5]
            victim_age = point['customdata'][6]
            distance = point['customdata'][7]
            air_temp = point['customdata'][8]
            water_temp = point['customdata'][9]
            injury_year = point['customdata'][10]
            prov_unprov = point['customdata'][11]
            outcome = point['customdata'][12]
            shark = point['customdata'][13]
            activity = point['customdata'][14]
            injury_location = point['customdata'][17]
            location = point['customdata'][18]
            site_cat = point['customdata'][19]
            shark_length = point['customdata'][20]
            time = point['customdata'][21]
            shark_s = point['customdata'][22]
            month = point['customdata'][23]
            reference = point['customdata'][24]

            # Dictionary where keys are aggregated human body region names, and values are lists of keywords extracted from the dataset
            region_dict = {
                "torso": ["torso", "torso, leg", "torso, leg, pelvic region", "torso, shoulder",
                          "arm, shoulder, torso", "shoulder, torso, leg", "torso, thigh",
                          "arm, torso", "hand, torso, calf", "hand, torso", "arm, torso, foot",
                          "arm, torso, pelvic region", "arm, torso, thigh", "arm, torso, leg",
                          "hand, torso, thigh", "arm, head, torso", "torso, pelvic region",
                          "head, torso", "arm, torso, head", "hand, arm, torso",
                          "arm, torso, hand, shoulder"],

                "leg": ["leg", "lower leg", "leg, pelvic region", "torso, leg", "leg, foot",
                        "leg, hand", "leg, torso", "leg, ankle", "leg, arm", "leg, other: multiple bites",
                        "leg; leg", "left leg", "right leg", "leg, thigh"],

                "thigh": ["thigh", "torso, thigh", "thigh, calf", "thigh, foot", "hand, thigh",
                          "thigh, calf, foot", "thigh, torso", "thigh, pelvic region",
                          "calf, thigh, pelvic region", "thigh, right", "leg, thigh", "calf",
                          "thigh, calf", "calf, foot", "hand, torso, calf", "calf, thigh, pelvic region"],

                "foot": ["foot", "thigh, foot", "calf, foot", "leg, foot", "left foot", "foot; ankle",
                         "hand, foot", "arm, foot"],

                "arm": ["arm", "arm, hand", "arm, shoulder, torso", "arm, torso", "arm, leg",
                        "arm, leg, pelvic region", "arm, torso, foot", "arm, torso, pelvic region",
                        "arm, torso, thigh", "arm, torso, leg", "arm, thigh", "arm, head, torso",
                        "arm, shoulder", "arm, torso, hand, shoulder", "hand, arm, torso",
                        "arm, torso, head", "arm, foot", "arm, hand, shoulder", "shoulder/arm",
                        "shoulder/arm", "torso, shoulder", "arm, shoulder, torso", "shoulder, torso, leg",
                        "arm, shoulder", "arm, hand, shoulder", "head, shoulder", "arm, torso, hand, shoulder"],

                "hand": ["hand", "arm, hand", "hand, torso, calf", "hand, torso", "hand, torso, thigh",
                         "hand, thigh", "hand, leg, torso", "hand, pelvic region", "hand, foot",
                         "hand, arm, torso", "head, hand"],

                "head": ["head", "head, torso", "arm, head, torso", "head, shoulder", "head, hand"],

                "pelvic region": ["pelvic region", "leg, pelvic region", "torso, leg, pelvic region",
                                  "arm, leg, pelvic region", "arm, torso, pelvic region",
                                  "thigh, pelvic region", "calf, thigh, pelvic region"],

                "other": ["other: body not recovered", "other: uninjured", "other: half of body recovered",
                          "fatal", "body not recovered", "leg, other: multiple bites"]
            }

            # Dictionary where keys are human body region names and values are lists of coordinates obtained from male_body_map.jpg 
            regions_male = {
                'head': [(282, 157), (272, 138), (260, 136), (262, 160), (272, 169), (283, 169), (290, 203), (306, 212),
                         (328, 222),
                         (339, 225), (356, 222), (371, 214), (384, 203), (389, 190), (394, 173), (406, 175), (416, 161),
                         (422, 142), (421, 132),
                         (413, 133), (404, 142), (400, 127), (392, 112), (376, 100), (357, 99), (342, 95), (332, 83),
                         (323, 68), (311, 94),
                         (297, 104), (288, 105), (283, 127), (282, 140)],
                'torso': [(226, 730), (255, 724), (288, 721), (318, 721), (347, 721), (397, 721), (452, 718),
                          (448, 687), (443, 640),
                          (443, 590), (453, 537), (459, 496), (468, 458), (475, 420), (481, 374), (459, 333),
                          (438, 291), (402, 291), (350, 289),
                          (300, 291), (263, 290), (221, 299), (231, 326), (220, 356), (211, 376), (214, 411),
                          (220, 449), (224, 482), (236, 523),
                          (244, 566), (245, 603), (243, 642), (237, 679), (227, 721)],

                'arm': [(154, 781), (157, 750), (167, 696), (177, 636), (190, 576), (202, 506), (214, 452), (209, 404),
                        (202, 358),
                        (192, 313), (175, 347), (163, 404), (153, 464), (144, 537), (129, 595), (122, 648), (117, 702),
                        (111, 752), (111, 771),
                        (126, 777), (149, 774)],

                'leg': [(227, 1203), (247, 1203), (272, 1199), (300, 1198), (301, 1228), (299, 1254), (300, 1285),
                        (301, 1318), (301, 1357),
                        (292, 1386), (287, 1417), (278, 1449), (276, 1480), (272, 1499), (247, 1503), (225, 1504),
                        (227, 1481), (230, 1448), (229, 1396),
                        (229, 1340), (229, 1303), (227, 1264), (227, 1227), (227, 1208)],

                'foot': [(273, 1494), (261, 1496), (238, 1500), (226, 1500), (208, 1533), (192, 1548), (165, 1573),
                         (147, 1581), (147, 1596),
                         (159, 1603), (174, 1605), (195, 1608), (209, 1597), (224, 1592), (244, 1576), (270, 1571),
                         (284, 1562), (284, 1538), (282, 1512), (277, 1494)],

                'pelvic region': [(236, 701), (271, 699), (334, 695), (399, 698), (445, 699), (451, 727), (458, 756),
                                  (446, 759), (418, 767),
                                  (400, 785), (376, 810), (363, 833), (339, 844), (323, 834), (311, 816), (291, 797),
                                  (264, 774), (235, 767), (218, 761), (220, 741), (222, 725), (232, 699)],

                'hand': [(150, 780), (132, 777), (113, 779), (113, 801), (112, 845), (117, 881), (130, 899), (142, 916),
                         (161, 923), (157, 901),
                         (149, 885), (147, 872), (150, 850), (158, 838), (163, 867), (163, 879), (172, 868), (172, 845),
                         (169, 813), (153, 784), (166, 803), ],

                'thigh': [(222, 766), (246, 767), (286, 795), (310, 818), (327, 833), (334, 856), (324, 917),
                          (320, 987), (319, 1038), (322, 1082),
                          (322, 1113), (288, 1115), (241, 1117), (219, 1117), (213, 1075), (209, 1023), (208, 966),
                          (207, 919), (206, 860), (207, 810), (212, 775)]
            }

            # Dictionary where keys are human body region names and values are lists of coordinates obtained from female_body_map.png
            regions_female = {
                'head': [(403, 318), (395, 318), (385, 307), (372, 300), (364, 284), (356, 279), (338, 265), (335, 258),
                         (334, 250),
                         (325, 244), (314, 230), (314, 219), (317, 215), (327, 214), (331, 209), (335, 201), (343, 182),
                         (352, 165), (371, 163),
                         (390, 154), (407, 150), (416, 136), (421, 129), (434, 127), (448, 128), (474, 145), (477, 156),
                         (480, 167), (485, 180),
                         (486, 188), (486, 200), (492, 199), (496, 199), (500, 205), (497, 214), (493, 224), (492, 235),
                         (482, 240), (480, 245),
                         (474, 258), (468, 264), (461, 271), (451, 286), (439, 294), (423, 307), (413, 311),
                         (400, 316)],

                'torso': [(229, 898), (230, 875), (240, 848), (256, 816), (267, 791), (275, 771), (284, 741),
                          (285, 700), (284, 664),
                          (272, 628), (263, 584), (254, 554), (249, 516), (248, 491), (243, 438), (243, 438),
                          (240, 423), (269, 418), (298, 415),
                          (334, 415), (366, 415), (408, 414), (454, 411), (505, 404), (532, 408), (554, 408),
                          (554, 440), (554, 474), (554, 511),
                          (557, 540), (548, 578), (543, 614), (534, 659), (529, 706), (526, 755), (555, 819),
                          (573, 843), (585, 874), (584, 898),
                          (558, 899), (520, 899), (489, 899), (444, 902), (380, 903), (336, 897), (286, 897),
                          (261, 894), (230, 899), ],

                'arm': [(140, 952), (139, 939), (134, 890), (132, 853), (133, 826), (143, 774), (161, 725), (166, 675),
                        (169, 637),
                        (170, 582), (170, 532), (170, 487), (180, 452), (203, 429), (226, 418), (247, 415), (253, 418),
                        (249, 449), (248, 469),
                        (248, 493), (248, 513), (245, 565), (240, 606), (229, 679), (224, 757), (220, 810), (215, 865),
                        (197, 928), (187, 972),
                        (180, 974), (156, 979), (144, 979)],

                'leg': [(315, 1846), (312, 1815), (308, 1769), (299, 1727), (294, 1690), (289, 1644), (285, 1614),
                        (284, 1578), (285, 1540),
                        (285, 1499), (281, 1442), (297, 1442), (313, 1442), (368, 1442), (380, 1478), (388, 1532),
                        (392, 1594), (390, 1647), (384, 1695),
                        (380, 1728), (375, 1777), (372, 1825), (377, 1855), (361, 1856), (345, 1860), (316, 1861)],

                'foot': [(215, 1932), (224, 1925), (237, 1919), (247, 1915), (258, 1909), (278, 1901), (306, 1875),
                         (315, 1866),
                         (326, 1863), (333, 1863), (345, 1863), (358, 1863), (367, 1865), (379, 1869), (389, 1892),
                         (389, 1911), (389, 1919),
                         (374, 1924), (359, 1924), (340, 1925), (324, 1925), (308, 1925), (289, 1927), (279, 1927),
                         (263, 1927), (245, 1928),
                         (224, 1930), (435, 1933), (461, 1933), (488, 1933), (553, 1933), (573, 1932), (586, 1932),
                         (598, 1932), (586, 1920),
                         (564, 1910), (541, 1895), (526, 1887), (512, 1879), (498, 1860), (476, 1857), (453, 1856),
                         (443, 1856), (438, 1856),
                         (431, 1866), (427, 1883), (425, 1900), (420, 1911), (427, 1923)],

                'pelvic region': [(406, 1040), (389, 1027), (372, 1017), (346, 1004), (295, 968), (272, 958),
                                  (256, 946), (239, 936),
                                  (230, 933), (228, 919), (228, 900), (265, 902), (310, 904), (360, 905), (470, 904),
                                  (519, 903), (553, 903), (581, 898),
                                  (582, 904), (583, 923), (570, 936), (539, 952), (521, 967), (503, 979), (476, 996),
                                  (450, 1016), (429, 1027), (410, 1041)],

                'hand': [(200, 1151), (191, 1146), (180, 1137), (173, 1123), (161, 1106), (157, 1080), (153, 1057),
                         (150, 1031), (148, 1000),
                         (146, 982), (145, 971), (160, 972), (175, 971), (185, 991), (197, 1018), (200, 1048),
                         (200, 1084), (203, 1112), (203, 1122), (199, 1143)],

                'thigh': [(275, 1390), (270, 1371), (260, 1330), (248, 1277), (240, 1221), (233, 1161), (224, 1102),
                          (220, 1045), (220, 1015),
                          (224, 990), (230, 933), (261, 952), (286, 969), (315, 981), (340, 1002), (367, 1020),
                          (390, 1034), (395, 1057), (390, 1120),
                          (385, 1177), (377, 1241), (371, 1294), (366, 1350), (365, 1387), (365, 1404), (334, 1408),
                          (298, 1407), (283, 1409)]
            }

            
            def map_to_region(location, region_dict):
                # Map a given location to a predefined region
                for region, keywords in region_dict.items():
                    if location in keywords:
                        return region # Return the region if the location matches any keyword
                return None

            def generate_body_map(injury_data, body_image_path, regions, region_dict):
                """
                Generates a body map highlighting injury regions based on input data.

                Parameters:
                    injury_data (str): The injury locations from the dataset.
                    body_image_path (str): Path to the body image.
                    regions (dict): Dictionary mapping body regions to coordinates.
                    region_dict (dict): Dictionary mapping injury keywords to body regions
                Returns:
                    str: Base64-encoded image URI for embedding in Dash.
                """

                # Convert injury locations to corresponding regions using the region dictionary
                locations = [map_to_region(loc.strip().lower(), region_dict) for loc in injury_data.split(',')]
                locations = list(filter(None, locations))

                if locations == ['other'] or injury_data == "unknown":
                    return "No information about the injury location."

                # Load image
                try:
                    body_image = Image.open(body_image_path).convert("RGBA")
                    # Add a white background in case the image has transparency
                    white_background = Image.new("RGBA", body_image.size, (255, 255, 255, 255))
                    body_image = Image.alpha_composite(white_background, body_image)
                except FileNotFoundError:
                    # Handle missing image file by generating an error message as a plot
                    fig, ax = plt.subplots(figsize=(5, 3))
                    ax.text(0.5, 0.5, 'Body image not found', fontsize=14, ha='center', va='center', color='red')
                    ax.axis('off')
                    buffer = BytesIO()
                    plt.savefig(buffer, format="png", bbox_inches='tight')
                    buffer.seek(0)
                    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                    buffer.close()
                    plt.close(fig)
                    return f"data:image/png;base64,{img_base64}"

                # Create plot
                fig, ax = plt.subplots(figsize=(8, 12))
                ax.imshow(body_image)

                ax.axis("off")  # Removes the coordinates and axes
                fig.patch.set_facecolor("none")  # Ensures no extra background is added

                # Add polygon patches to highlight the regions corresponding to the injuries
                patches = []
                for region, coords in regions.items():
                    if region in locations:
                        polygon = Polygon(coords, closed=True) # Create a polygon from coordinates.
                        patches.append(polygon)

                if patches:
                    p = PatchCollection(patches, facecolor='red', alpha=0.5, edgecolor='black')
                    ax.add_collection(p)

                # Save the resulting plot to a buffer as a Base64-encoded image
                buffer = BytesIO()
                plt.savefig(buffer, format="png", bbox_inches='tight', transparent=True)
                buffer.seek(0)
                img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                buffer.close()
                plt.close(fig)

                return f"data:image/png;base64,{img_base64}"

            # Gender-specific logic to generate the appropriate body map
            if gender == "female":
                img_src = generate_body_map(
                    injury_location,
                    "jbi100_app/assets/female_body_map.png",
                    regions_female,
                    region_dict,
                )
            else:
                img_src = generate_body_map(
                    injury_location,
                    "jbi100_app/assets/male_body_map.jpg",
                    regions_male,
                    region_dict,
                )
            # Display a message if no injury location information is available
            if img_src == "No information about the injury location.":
                body_map_div = html.Div(
                    "No information about the injury location.",
                    style={"color": "red", "fontSize": "20px"}
                )
            else:
                body_map_div = html.Div(
                    html.Img(
                        src=img_src,
                        style={
                            "width": "60%",
                            "height": "auto",
                            "marginBottom": "20px"
                        }
                    ),
                    style={
                        "textAlign": "left",
                        "marginBottom": "20px",
                        "display": "inline-block",
                        "width": "27%",
                    }
                )

            # Return the table for Single-Case filters, and heatmap
            return html.Div([
                body_map_div,

                # Div for the single-case filter
                html.Div([
                    html.Table([
                        html.Tr([
                            html.Td('Case Details',
                                    style={"color": "#000080",
                                           "fontWeight": "bold",
                                           "padding": "10px",
                                           "textAlign": "left",
                                           'font-size': '20px',
                                           'letter-spacing': '2px',
                                           'text-decoration': 'underline'}),
                            html.Td(),
                            html.Td('Environment Details',
                                    style={"color": "#000080",
                                           "fontWeight": "bold",
                                           "padding": "10px",
                                           "textAlign": "left",
                                           'font-size': '20px',
                                           'letter-spacing': '2px',
                                           'text-decoration': 'underline'}
                                    ),
                            html.Td(),
                            html.Td('Shark Details',
                                    style={"color": "#000080",
                                           "fontWeight": "bold",
                                           "padding": "10px",
                                           "textAlign": "left",
                                           'font-size': '20px',
                                           'letter-spacing': '2px',
                                           'text-decoration': 'underline'}
                                    ),
                            html.Td(),
                            html.Td('Victim Details',
                                    style={"color": "#000080",
                                           "fontWeight": "bold",
                                           "padding": "10px",
                                           "textAlign": "left",
                                           'font-size': '20px',
                                           'letter-spacing': '2px',
                                           'text-decoration': 'underline'}
                                    )

                        ]),
                        html.Tr([
                            html.Td('Year-Month: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f'{injury_year}-{month}', style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Air temperature: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f"{air_temp}°C", style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Common name: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(shark, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Gender: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(gender, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"})

                        ]),
                        html.Tr([
                            html.Td('Time: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(time, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Water temperature: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f"{water_temp}°C", style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Scientific name: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(shark_s, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Age: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(victim_age, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"})


                        ]),

                        html.Tr([
                            html.Td('Location: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(location, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Site category: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(site_cat, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Shark length: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f'{shark_length} meters', style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Victim activity: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(activity, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"})

                        ]),

                        html.Tr([
                            html.Td('Distance to shore: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f"{distance:.2f} meters", style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Present at time of bite: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(presence_bite, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Provocative act: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(p_act, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Injury severity: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(inj_severity, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"})

                        ]),
                        html.Tr([
                            html.Td('Outcome: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(outcome, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td(),
                            html.Td(),
                            html.Td('Shark behaviour: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(sh_behaviour, style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),
                            html.Td('Injury location: ', style={"color": "#4A90E2", "fontWeight": "bold", "padding": "10px",
                                           "textAlign": "left"}),
                            html.Td(f'{injury_location} (see image)', style={"color": "#2E2E2E", "fontWeight": "bold", "padding": "10px",
                                                       "textAlign": "left"}),

                        ]),
                        html.Tr([
                            html.Td('Reference: ', style={'padding': '10px',
                                                          'textAlign': 'left',
                                                          'font-style': 'italic'}),
                            html.Td(reference, style={'padding': '10px',
                                                      'textAlign': 'left'})
                        ])
                    ]
                        , style={"width": "90%",
                                 "margin": "20px auto",
                                 "backgroundColor": "#CBD2D4",
                                 "boxShadow": "0 4px 8px rgba(0, 0, 0, 0)"}),  # Style for the table
                ], style={"width": "73%",
                          "display": "inline-block",
                          "vertical-align": "top",
                          "marging": "0",
                          "padding": "0"}),  # Style for the single case filter subdiv
            ],
                style={"height": "auto",
                       "padding": "20px"}  # Style for the whole div where body and single case filters
            )

        return html.P("Click on a data point to explore single-case details.",
                      style={"textAlign": "center"})  # If on single case, but no points on map clicked

    # Multi-case Content (default)
    return html.Div([

        # Left-side div for parallel coordinate plot
        html.Div([
            html.Label("Select 4 Attributes for Parallel Categories Plot:", style={
                'margin-bottom': '10px', 'display': 'block', 'font-weight': 'bold'}),
            dcc.Dropdown(
                id='pcp-attributes-dropdown',
                options=[
                    {'label': 'Provoked/Unprovoked', 'value': 'Provoked/unprovoked'},
                    {'label': 'Fatal/Non-Fatal', 'value': 'Victim.injury'},
                    {'label': 'Victim Activity', 'value': 'Victim.activity'},
                    {'label': 'Shark Species', 'value': 'Shark.common.name'},
                    {'label': 'State', 'value': 'State'},
                    {'label': 'Site Category', 'value': 'Site.category'},
                    {'label': 'Season', 'value': 'Incident.month'}
                ],
                value=['Provoked/unprovoked', 'Victim.injury', 'Victim.activity', 'Incident.month'],
                # Default 4 attributes
                multi=True,  # Allow multiple selection
                style={"width": "100%"}
            ),

            # Graph for the PCP
            html.Div([dcc.Graph(id='pcp-plot',
                                style={"height": "500px", 'width': '95%'})],
                     style={'display': 'flex', 'align-items': 'center', 'justify-content': 'center'})
        ],
            id='pcp-holder',  # ID for the parallel coordinate plot holder
            style={
                "width": "59%",  # Adjust width for left side
                "display": "inline-block",
                "vertical-align": "top",
                "padding": "10px",
                "box-sizing": "border-box",
                "border": "1px solid #ccc",  # Optional: for visual separation
                "border-radius": "5px",
                'height': '600px'
            }),
        # Right-side div for monthly distribution bar chart
        html.Div([
            html.Figcaption("Shark Incidents by Month",
                            style={"textAlign": "center", "color": "#001F3F", "fontFamily": 'Arial, sans-serif',
                                   "fontWeight": "bold"}),
            dcc.Graph(
                id='month-bar-chart',
                figure=month_fig  # Add the figure here
            )],
            style={
                "width": "39%",  # Adjust width for right side
                "display": "inline-block",
                "vertical-align": "top",
                "padding": "10px",
                "box-sizing": "border-box",
                "border": "1px solid #ccc",  # Optional: for visual separation
                "border-radius": "5px",
                'height': '600px',
            }
        ),
    ],
        style={
            "justify-content": "space-between",  # Space between divs
            "padding": "10px",
        }
    )


# Callback for updating fatal nonfatal barchart
@app.callback(
    Output('fatal/nonfatal-bar', 'figure'),
    Input('decade-range-slider', 'value'),
    Input('provoked/unprovoked-radio', 'value'),
    Input('fatal/nonfatal-bar', 'clickData'),
    Input('state-bar', 'selectedData'),
    Input('month-bar-chart', 'clickData')
)
def update_fatal_nonfatal_bar(range, pupVal, fnfClick, stateSelect, month_click):
    df = df_Shark.copy()

    color_discrete_map = {'non-fatal': 'green',
                          'fatal': 'red',
                          'unknown': 'black'}

    # apply filters
    if range:
        min_date, max_date = range
        df = df[(df['Decade'] >= min_date) & (df['Decade'] <= max_date)]

    if pupVal:
        if pupVal != 'all':
            df = df[df['Provoked/unprovoked'] == pupVal]

    if stateSelect:
        selected_states = [s['y'] for s in stateSelect['points']]
        df = df[df['State'].isin(selected_states)]

    # highlight selected data by graying out other colors
    if fnfClick:
        category = fnfClick['points'][0]['x']
        for cat in color_discrete_map.keys():
            if cat != category:
                color_discrete_map[cat] = 'gray'

    if month_click:  # choocing only required values from decade_df based on the month selected in barchart
        selected_month = month_click['points'][0]['x']
        df = df[df['Incident.month'] == selected_month]

    df_fnf = df.groupby('Fatal/nonfatal').size().reset_index()
    df_fnf.columns = ['Fatal/nonfatal', 'count']
    df_fnf['%'] = (df_fnf['count'] / len(df) * 100).round(1)

    fig = px.bar(df_fnf, x='Fatal/nonfatal', y='count',
                 category_orders={'Fatal/nonfatal': ['non-fatal', 'fatal', 'unknown']},
                 color='Fatal/nonfatal',
                 color_discrete_map=color_discrete_map,
                 text='%',
                 hover_data={'%': True})

    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), showlegend=False, paper_bgcolor='#D6E4EB')
    # fig.update_yaxes(range=[0, 100])

    return fig


# Callback for state bar chart
@app.callback(
    Output('state-bar', 'figure'),
    Input('decade-range-slider', 'value'),
    Input('fatal/nonfatal-bar', 'clickData'),
    Input('provoked/unprovoked-radio', 'value'),
    Input('month-bar-chart', 'clickData')
)
def state_bar(range, fnfClick, pupVal, month_click):
    df = df_Shark.copy()

    # apply filters
    if range:
        min_date, max_date = range
        df = df[(df['Decade'] >= min_date) & (df['Decade'] <= max_date)]

    if pupVal:
        if pupVal != 'all':
            df = df[df['Provoked/unprovoked'] == pupVal]

    # update color based on fatal/nonfatal
    marker_color = 'blue'

    if fnfClick:
        category = fnfClick['points'][0]['x']
        df = df[df['Fatal/nonfatal'] == category]
        if category == 'fatal':
            marker_color = 'red'
        if category == 'non-fatal':
            marker_color = 'green'

    if month_click:  # choocing only required values from df based on the month selected in barchart
        selected_month = month_click['points'][0]['x']
        df = df[df['Incident.month'] == selected_month]

    df_st = df.groupby('State').size().reset_index()
    df_st.columns = ['State', 'count']
    df_st = df_st.sort_values(by='count')
    df_st['%'] = (df_st['count'] / len(df) * 100).round(1)

    fig = px.bar(df_st, x='count', y='State', orientation='h', hover_data={'%': True}, text='%')

    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='#D6E4EB')

    # Set custom color and opacity for the bars
    fig.update_traces(marker_color=marker_color)

    return fig


# Callback for updating month bar chart
@app.callback(
    Output('month-bar-chart', 'figure'),  # Updates the month bar chart
    [
        Input('decade-range-slider', 'value'),  # Decade range slider
        Input('state-bar', 'selectedData'),  # State bar chart filter
        Input('fatal/nonfatal-bar', 'clickData'),  # Fatal/Non-Fatal bar chart
        Input('provoked/unprovoked-radio', 'value'),  # Provoked/Unprovoked selector
        Input('month-bar-chart', 'clickData'),
    ]
)
def update_month_chart(selected_range, selected_states, fatal_click, provoked_value, month_click):
    # Copy the original DataFrame
    df = df_Shark.copy()

    # Apply decade range filter
    if selected_range:
        start_decade, end_decade = selected_range
        df = df[(df['Decade'] >= start_decade) & (df['Decade'] <= end_decade)]

    # Apply provoked/unprovoked filter
    if provoked_value and provoked_value != 'all':
        df = df[df['Provoked/unprovoked'] == provoked_value]

    # Apply fatal/non-fatal filter
    if fatal_click:
        selected_category = fatal_click['points'][0]['x']
        df = df[df['Fatal/nonfatal'] == selected_category]

    # Apply state filter
    if selected_states:
        selected_states_list = [point['y'] for point in selected_states['points']]
        df = df[df['State'].isin(selected_states_list)]

    # Ensure Incident.month is in the correct format
    if df['Incident.month'].dtype == 'int64' or df['Incident.month'].dtype == 'float64':
        # Convert numeric months to full names
        df['Incident.month'] = df['Incident.month'].apply(lambda x: calendar.month_name[int(x)])
    elif df['Incident.month'].dtype == 'object' and not df['Incident.month'].str.isdigit().all():
        # Assume it already contains full month names; no conversion needed
        pass
    else:
        # Convert string numbers to full month names
        df['Incident.month'] = df['Incident.month'].astype(int).apply(lambda x: calendar.month_name[x])

    # Group data by month
    month_counts = df['Incident.month'].value_counts().reset_index()
    month_counts.columns = ['Month', 'Incidents']
    month_counts['Season'] = month_counts['Month'].map(month_to_season)
    month_counts = month_counts.sort_values(
        by='Month',
        key=lambda x: x.map(lambda m: list(calendar.month_name).index(m))
    )

    # highlight selected season by graying out other colors
    if month_click:
        # Get the clicked month (e.g., "January")
        selected_month = month_click['points'][0]['x']

        # Map the month to its corresponding season
        month_to_season_map = {
            'January': 'Summer', 'February': 'Summer', 'December': 'Summer',
            'March': 'Autumn', 'April': 'Autumn', 'May': 'Autumn',
            'June': 'Winter', 'July': 'Winter', 'August': 'Winter',
            'September': 'Spring', 'October': 'Spring', 'November': 'Spring'
        }
        selected_season = month_to_season_map[selected_month]

        # Create a copy of seasonal_colors to modify
        updated_colors = {key: 'gray' for key in seasonal_colors.keys()}  # Default all to gray
        # Highlight the selected season
        updated_colors[selected_season] = seasonal_colors[selected_season]
    else:
        # If no selection, use the default colors
        updated_colors = seasonal_colors.copy()

    # Create updated figure
    updated_fig = px.bar(
        month_counts,
        x='Month',
        y='Incidents',
        color='Season',
        color_discrete_map=updated_colors,
        category_orders={"Month": list(calendar.month_name)[1:]}
    )

    # Update layout for the new figure
    updated_fig.update_layout(
        title="Shark Incidents by Month",
        xaxis_title="Month",
        yaxis_title="Number of Incidents",
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#D6E4EB',
        font=dict(color='black'),
        legend=dict(
            title="Seasons",
            yanchor="top",
            y=0.9,
            xanchor="left",
            x=1.02,
            bgcolor="rgba(255, 255, 255, 0.5)"
        )
    )

    return updated_fig


@app.callback(
    Output('pcp-plot', 'figure'),  # Keeping the same ID for consistency
    [Input('pcp-attributes-dropdown', 'value'),  # Dropdown for attribute selection
     Input('decade-range-slider', 'value')]  # Decade range slider
)
def update_parallel_categories_plot(selected_attributes, selected_range):
    # Ensure at least 4 attributes are selected
    if len(selected_attributes) < 4:
        selected_attributes = ['Provoked/unprovoked', 'Victim.injury', 'Victim.activity', 'Incident.month']

    # Limit to the first 4 attributes
    selected_attributes = selected_attributes[:4]

    # Create a filtered copy of the dataset
    df_pcp = df_Shark.copy()

    # Apply a decade range filter
    if selected_range:
        start_decade, end_decade = selected_range
        df_pcp = df_pcp[(df_pcp['Decade'] >= start_decade) & (df_pcp['Decade'] <= end_decade)]

    # Simplify categories in 'Shark.common.name' and 'Victim.activity'
    threshold = len(df_pcp) * 0.05
    value_counts = df_pcp['Shark.common.name'].value_counts()
    values_to_keep = value_counts[value_counts > threshold].index
    df_pcp['Shark.common.name'] = df_pcp['Shark.common.name'].apply(
        lambda x: x if x in values_to_keep else 'rest'
    )

    value_counts2 = df_pcp['Victim.activity'].value_counts()
    values_to_keep2 = value_counts2[value_counts2 > threshold].index
    df_pcp['Victim.activity'] = df_pcp['Victim.activity'].apply(
        lambda x: x if x in values_to_keep2 else 'rest'
    )

    season_mapping = {
        1: 'summer', 2: 'summer', 12: 'summer',  # Summer
        3: 'autumn', 4: 'autumn', 5: 'autumn',  # Autumn
        6: 'winter', 7: 'winter', 8: 'winter',  # Winter
        9: 'spring', 10: 'spring', 11: 'spring',  # Spring
        'January': 'summer', 'February': 'summer', 'December': 'summer',  # Summer (string months)
        'March': 'autumn', 'April': 'autumn', 'May': 'autumn',  # Autumn
        'June': 'winter', 'July': 'winter', 'August': 'winter',  # Winter
        'September': 'spring', 'October': 'spring', 'November': 'spring'  # Spring
    }

    # Apply the mapping to the 'Incident.month' column
    df_pcp['Incident.month'] = df_pcp['Incident.month'].apply(
        lambda x: season_mapping.get(x) if x in season_mapping else None  # Handle missing or invalid values gracefully
    )

    fatality = {'uninjured': 'non-fatal', 'injured': 'non-fatal', 'Injured': 'non-fatal', 'injury': 'non-fatal'}
    df_pcp.replace({'Victim.injury': fatality}, inplace=True)

    # Map dropdown labels to user-friendly axis labels
    dropdown_to_labels = {
        'Provoked/unprovoked': 'Provoked/Unprovoked',
        'Victim.injury': 'Fatal/Non-Fatal',
        'Victim.activity': 'Victim Activity',
        'Incident.month': 'Season',
        'State': 'State',
        'Shark.common.name': 'Shark Species',
        'Site.category': 'Site Category'
    }

    # Rename columns for display
    df_pcp = df_pcp.rename(columns=dropdown_to_labels)

    # Create the Parallel Categories Plot
    fig = px.parallel_categories(
        df_pcp,
        dimensions=[dropdown_to_labels[attr] for attr in selected_attributes],  # Map selected attributes to labels
        color=df_pcp[dropdown_to_labels[selected_attributes[0]]].astype('category').cat.codes,
        # Use the first attribute for coloring
        color_continuous_scale='Viridis'
    )

    # Update layout for consistent styling
    fig.update_layout(
        paper_bgcolor='#D6E4EB',
        plot_bgcolor='#EAEAEA',
        font=dict(color='black', size=14),
        margin=dict(l=50, r=50, t=30, b=30)  # Adjust margins for spacing
    )

    return fig


# Adding a shark div as footer for our app
footer_div = html.Div(
    children=["🦈" * 40],  # Repeat the shark emoji to fill the horizontal space
    style={
        'background': '#000080',  # Navy blue background
        'textAlign': 'center',  # Center-align content
        'justifyContent': 'center',  # Horizontally center the emojis
        'padding': '5px',  # Padding for spacing
        'borderRadius': '15px',  # Rounded corners
        'boxShadow': '0 4px 8px rgba(0, 0, 0, 0.2)',  # Subtle shadow for depth
        'height': '50px',  # Fixed height
        'marginTop': '5px',  # Spacing from other elements
        'fontSize': '24px',  # Increase emoji size
        'letterSpacing': '12px',
        'overflow': 'hidden',  # Prevent content overflow
        'whiteSpace': 'nowrap'  # Ensure emojis stay on a single line
    }
)

# Add the div to the app layout
app.layout.children.append(footer_div)

if __name__ == '__main__':
    app.run_server(debug=False, dev_tools_ui=False)