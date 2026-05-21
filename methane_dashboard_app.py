from pathlib import Path
import re

import dash
import dash_bootstrap_components as dbc
import numpy as np
import plotly.graph_objs as go
from dash import Input, Output, dcc, html


GE_PER_KG_DMI = 18.45
MJ_PER_KG_CH4 = 55.65
FT3_TO_M3 = 0.0283168
MINUTES_PER_YEAR = 60 * 24 * 365
P = 101325
T = 297
R = 8.314
MM_CH4 = 0.01604
GAS_VOL = P / (R * T)
LBS_TO_KG = 1 / 2.20462

APP_TITLE = "Methane Emissions Dashboard"
LOGO_PATH = Path(__file__).with_name("Plata Lab MIT.png")
LIGHT_BLUE = "#e6f1ff"
PANEL_BLUE = "#f3f5f7"


def build_header():
    logo = (
        html.Img(src="/assets/Plata Lab MIT.png", style={"height": "60px"})
        if LOGO_PATH.exists()
        else html.Div(
            "Plata Lab",
            style={
                "height": "60px",
                "display": "flex",
                "alignItems": "center",
                "fontWeight": "bold",
                "fontSize": "22px",
            },
        )
    )

    return dbc.Row(
        [
            dbc.Col(
                logo,
                width="auto",
                style={
                    "backgroundColor": "transparent",
                    "padding": "10px 16px",
                    "display": "flex",
                    "alignItems": "center",
                },
            ),
            dbc.Col(
                html.H1(
                    APP_TITLE,
                    className="text-center",
                    style={
                        "fontFamily": "Helvetica",
                        "color": "black",
                        "padding": "10px",
                    },
                ),
                style={
                    "backgroundColor": "transparent",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "center",
                },
            ),
        ],
        align="center",
        className="mb-4",
        style={
            "backgroundColor": LIGHT_BLUE,
            "borderRadius": "0",
            "marginBottom": "24px",
        },
    )


def get_methane_production_section():
    return html.Div(
        [
            html.H3(
                "Step 1: Estimating Methane Production",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            html.P(
                                "Dry Matter Intake (DMI) is a key driver of methane production "
                                "in dairy cows because feed intake directly influences enteric "
                                "fermentation and methane generation."
                            )
                        ],
                        title="About Methane Production Estimates and Dry Matter Intake",
                    )
                ],
                style={"fontFamily": "Helvetica", "marginBottom": "15px"},
            ),
            html.H4(
                "Barn Volume and Number of Cows",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.CardBody(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Dry Matter Intake (DMI)",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontSize": "24px",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dbc.InputGroup(
                                                [
                                                    dbc.Input(
                                                        id="dmi",
                                                        type="number",
                                                        value=26,
                                                        min=0,
                                                        step=0.1,
                                                        style={
                                                            "backgroundColor": "#f0f0f0",
                                                            "border": "none",
                                                            "padding": "10px",
                                                        },
                                                    ),
                                                    dbc.Select(
                                                        id="dmi-units",
                                                        options=[
                                                            {"label": "kg/day", "value": "kg"},
                                                            {
                                                                "label": "lbs/day",
                                                                "value": "lbs",
                                                            },
                                                        ],
                                                        value="kg",
                                                        style={"maxWidth": "120px"},
                                                    ),
                                                ],
                                                className="mb-3",
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        id="methane-output",
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "20px",
                                            "fontFamily": "Helvetica",
                                            "borderRadius": "5px",
                                            "fontSize": "24px",
                                            "fontWeight": "bold",
                                            "textAlign": "center",
                                            "height": "100%",
                                            "display": "flex",
                                            "alignItems": "center",
                                            "justifyContent": "center",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                        ]
                    ),
                    html.Div(style={"height": "40px"}),
                    dcc.Graph(id="methane-production-plot", style={"height": "450px"}),
                    dbc.Accordion(
                        [
                            dbc.AccordionItem(
                                [
                                    html.P(
                                        "Methane production is estimated using the formula:",
                                        style={"marginBottom": "12px", "fontWeight": "600"},
                                    ),
                                    html.Div(
                                        "CH₄ (kg/year) = (DMI × GE × Ym × 365) / (100 × MJ per kg CH₄)",
                                        style={
                                            "fontFamily": "Menlo, Monaco, monospace",
                                            "fontSize": "16px",
                                            "backgroundColor": "#f7f9fc",
                                            "border": "1px solid #d7dde5",
                                            "borderRadius": "10px",
                                            "padding": "14px 16px",
                                            "marginBottom": "14px",
                                            "color": "#c7257e",
                                        },
                                    ),
                                    html.P(
                                        "Variable definitions:",
                                        style={"marginBottom": "8px", "fontWeight": "600"},
                                    ),
                                    html.Ul(
                                        [
                                            html.Li("CH₄: methane emitted per cow per year."),
                                            html.Li("DMI: dry matter intake in kg of feed per day."),
                                            html.Li("GE: gross energy content of the feed, set here to 18.45 MJ/kg DMI."),
                                            html.Li("Ym: methane yield factor, the percent of gross energy converted to methane, set here to 6.5%."),
                                            html.Li("365: converts daily intake into an annual estimate."),
                                            html.Li("MJ per kg CH₄: energy content of methane, used to convert feed energy into methane mass."),
                                        ],
                                        style={"marginBottom": "10px"},
                                    ),
                                    html.P(
                                        "This means the model starts from how much feed a cow eats, "
                                        "converts that feed into gross energy intake, estimates the "
                                        "fraction lost as methane, and then expresses the result as "
                                        "kg of CH₄ per year.",
                                        style={"marginBottom": "0"},
                                    ),
                                ],
                                title=html.Span(
                                    "View Calculation Details",
                                    style={"fontWeight": "700"},
                                ),
                            )
                        ],
                        start_collapsed=True,
                        style={"fontFamily": "Helvetica", "fontSize": "14px"},
                    ),
                ]
            ),
        ],
        style={"marginBottom": "30px"},
    )


def get_ventilation_section():
    return html.Div(
        [
            html.H3(
                "Step 2: Influence of Air Ventilation",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            html.P(
                                "Ventilation strongly affects methane concentrations in "
                                "dairy barns as higher flow rates bring more air into the "
                                "barn, diluting the methane emitted by the cows. Lower "
                                "levels of methane make it's removal more challenging."
                            )
                        ],
                        title="About Ventilation Practices",
                    )
                ],
                style={"fontFamily": "Helvetica", "marginBottom": "15px"},
            ),
            dbc.CardBody(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Number of Cows",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dbc.Input(
                                                id="num-cows",
                                                type="number",
                                                value=1000,
                                                min=1,
                                                style={
                                                    "backgroundColor": "#f0f0f0",
                                                    "border": "none",
                                                    "padding": "10px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                            "height": "100%",
                                        },
                                    )
                                ],
                                md=4,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Barn Volume (ft³)",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dbc.Input(
                                                id="barn-volume",
                                                type="number",
                                                value=1000000,
                                                min=100,
                                                style={
                                                    "backgroundColor": "#f0f0f0",
                                                    "border": "none",
                                                    "padding": "10px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                            "height": "100%",
                                        },
                                    )
                                ],
                                md=4,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Cow Density (ft³/cow)",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            html.Div(
                                                id="cow-density-output",
                                                style={"fontSize": "20px", "padding": "10px"},
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                            "height": "100%",
                                        },
                                    )
                                ],
                                md=4,
                            ),
                        ]
                    ),
                    html.Div(style={"height": "15px"}),
                    dcc.Graph(id="cow-density-plot", style={"height": "500px"}),
                    html.Div(style={"height": "25px"}),
                    html.H4(
                        "Air Flow Rate",
                        style={
                            "fontWeight": "bold",
                            "color": "black",
                            "marginBottom": "15px",
                        },
                    ),
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Air Changes per Hour (ACH)",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dbc.Input(
                                                id="ach",
                                                type="number",
                                                value=40,
                                                min=1,
                                                style={
                                                    "backgroundColor": "#f0f0f0",
                                                    "border": "none",
                                                    "padding": "10px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                            "height": "100%",
                                        },
                                    )
                                ],
                                md=4,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "CFM per Cow",
                                                style={
                                                    "fontFamily": "Helvetica",
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            html.Div(
                                                id="cfm-output",
                                                style={"fontSize": "20px", "padding": "10px"},
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                            "height": "100%",
                                        },
                                    )
                                ],
                                md=4,
                            ),
                        ]
                    ),
                    html.Div(style={"height": "15px"}),
                    dcc.Graph(id="air-flow-plot", style={"height": "500px"}),
                ]
            ),
        ],
        style={"marginBottom": "30px"},
    )


def get_methane_concentration_section():
    return html.Div(
        [
            html.H3(
                "Step 3: Estimate of Methane Concentration",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            html.P(
                                "This section estimates CH4 concentration using your methane "
                                "production, ventilation rate, cow count, and barn volume inputs."
                            )
                        ],
                        title="About Methane Concentration Estimation",
                    )
                ],
                style={"fontFamily": "Helvetica", "marginBottom": "15px"},
            ),
            dbc.CardBody(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                html.Div(
                                    id="ch4-prod-display",
                                    style=output_box_style(),
                                ),
                                md=4,
                            ),
                            dbc.Col(
                                html.Div(
                                    id="cfm-conc-display",
                                    style=output_box_style(),
                                ),
                                md=4,
                            ),
                            dbc.Col(
                                html.Div(
                                    id="ch4-ppm-display",
                                    style=output_box_style(),
                                ),
                                md=4,
                            ),
                        ],
                        className="mb-4",
                    ),
                    dcc.Graph(id="ch4-concentration-plot", style={"height": "500px"}),
                    dbc.Accordion(
                        [
                            dbc.AccordionItem(
                                [
                                    html.P(
                                        "Methane concentration is estimated using the methane "
                                        "production rate per cow and the ventilation-driven air "
                                        "flow per cow.",
                                        style={"marginBottom": "12px", "fontWeight": "600"},
                                    ),
                                    html.Div(
                                        "CH₄ concentration (ppm) = (CH₄ mol/year ÷ air mol/year) × 10⁶",
                                        style={
                                            "fontFamily": "Menlo, Monaco, monospace",
                                            "fontSize": "16px",
                                            "backgroundColor": "#f7f9fc",
                                            "border": "1px solid #d7dde5",
                                            "borderRadius": "10px",
                                            "padding": "14px 16px",
                                            "marginBottom": "12px",
                                            "color": "#c7257e",
                                        },
                                    ),
                                    html.Div(
                                        "CH₄ mol/year = CH₄ kg/year ÷ molecular mass of CH₄",
                                        style={
                                            "fontFamily": "Menlo, Monaco, monospace",
                                            "fontSize": "15px",
                                            "backgroundColor": "#f7f9fc",
                                            "border": "1px solid #d7dde5",
                                            "borderRadius": "10px",
                                            "padding": "12px 16px",
                                            "marginBottom": "12px",
                                            "color": "#495057",
                                        },
                                    ),
                                    html.Div(
                                        "air mol/year = air flow (m³/year) × molar density of air",
                                        style={
                                            "fontFamily": "Menlo, Monaco, monospace",
                                            "fontSize": "15px",
                                            "backgroundColor": "#f7f9fc",
                                            "border": "1px solid #d7dde5",
                                            "borderRadius": "10px",
                                            "padding": "12px 16px",
                                            "marginBottom": "14px",
                                            "color": "#495057",
                                        },
                                    ),
                                    html.P(
                                        "Variable definitions:",
                                        style={"marginBottom": "8px", "fontWeight": "600"},
                                    ),
                                    html.Ul(
                                        [
                                            html.Li("CH₄ kg/year: methane mass emitted per cow per year from Step 1."),
                                            html.Li("CH₄ mol/year: methane converted from mass to moles using the molecular mass of methane."),
                                            html.Li("CFM/cow: cubic feet per minute of ventilation air per cow."),
                                            html.Li("air flow (m³/year): annualized ventilation air volume per cow after converting from CFM to cubic meters."),
                                            html.Li("air mol/year: total moles of air delivered per cow per year."),
                                            html.Li("ppm: parts per million by mole fraction, calculated as methane moles divided by air moles and multiplied by 10⁶."),
                                        ],
                                        style={"marginBottom": "10px"},
                                    ),
                                    html.P(
                                        "In practice, the model converts methane production into "
                                        "moles, converts ventilation into the total amount of air "
                                        "passing each cow over a year, and then computes methane "
                                        "as a ppm concentration in that airflow.",
                                        style={"marginBottom": "0"},
                                    ),
                                ],
                                title=html.Span(
                                    "View Calculation Details",
                                    style={"fontWeight": "700"},
                                ),
                            )
                        ],
                        start_collapsed=True,
                        style={"fontFamily": "Helvetica", "fontSize": "14px", "marginTop": "16px"},
                    ),
                ]
            ),
        ],
        style={"marginBottom": "30px"},
    )


def get_breakeven_temperature_section():
    return html.Div(
        [
            html.H3(
                "Breakeven Reaction Temperature",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.CardBody(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Methane Concentration (ppm)",
                                                style={"fontWeight": "bold"},
                                            ),
                                            dcc.Slider(
                                                id="breakeven-ch4",
                                                min=2,
                                                max=200,
                                                step=1,
                                                value=50,
                                                marks={i: str(i) for i in range(0, 201, 50)},
                                                tooltip={
                                                    "placement": "bottom",
                                                    "always_visible": True,
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "20px",
                                            "borderRadius": "5px",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Heat Exchanger Efficiency (%)",
                                                style={"fontWeight": "bold"},
                                            ),
                                            dcc.Slider(
                                                id="breakeven-hx",
                                                min=0,
                                                max=90,
                                                step=10,
                                                value=90,
                                                marks={0: "0%", 90: "90%"},
                                                tooltip={
                                                    "placement": "bottom",
                                                    "always_visible": True,
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "20px",
                                            "borderRadius": "5px",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                        ],
                        className="mb-4",
                    ),
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "Energy Source",
                                                style={"fontWeight": "bold"},
                                            ),
                                            dbc.Select(
                                                id="breakeven-energy",
                                                options=[
                                                    {"label": "Wind", "value": "Wind"},
                                                    {"label": "Solar", "value": "Solar"},
                                                    {"label": "Grid", "value": "Grid"},
                                                    {
                                                        "label": "Natural Gas",
                                                        "value": "Natural Gas",
                                                    },
                                                ],
                                                value="Solar",
                                                style={
                                                    "backgroundColor": "#f0f0f0",
                                                    "padding": "10px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                            dbc.Col(
                                [
                                    html.Div(
                                        [
                                            html.Label(
                                                "GWP Timescale",
                                                style={"fontWeight": "bold"},
                                            ),
                                            dbc.Select(
                                                id="breakeven-gwp",
                                                options=[
                                                    {"label": "20-year (82)", "value": 82},
                                                    {"label": "100-year (28)", "value": 28},
                                                ],
                                                value=82,
                                                style={
                                                    "backgroundColor": "#f0f0f0",
                                                    "padding": "10px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "backgroundColor": "white",
                                            "padding": "15px",
                                            "borderRadius": "5px",
                                        },
                                    )
                                ],
                                md=6,
                            ),
                        ],
                        className="mb-4",
                    ),
                    html.Div(
                        [
                            html.Div(
                                id="breakeven-output",
                                style={
                                    "backgroundColor": "white",
                                    "padding": "15px",
                                    "borderRadius": "5px",
                                    "fontSize": "18px",
                                    "fontWeight": "bold",
                                    "textAlign": "center",
                                    "color": "black",
                                },
                            )
                        ],
                        style={"marginBottom": "15px"},
                    ),
                    html.Div(
                        "The breakeven reactor temperature is the maximum operating "
                        "temperature at which the system remains climate beneficial.",
                        style={
                            "backgroundColor": "white",
                            "padding": "15px",
                            "borderRadius": "5px",
                            "fontSize": "15px",
                            "color": "black",
                            "marginBottom": "15px",
                        },
                    ),
                    dcc.Graph(id="bkt-plot", style={"height": "500px"}),
                ]
            ),
        ],
        style={"marginBottom": "30px"},
    )


def get_cost_per_net_removal_section():
    return html.Div(
        [
            html.H3(
                "Cost per Net Removal",
                style={"fontWeight": "bold", "color": "black", "marginBottom": "15px"},
            ),
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            html.P(
                                "This section estimates energy cost per net CO2e removed as "
                                "methane concentration changes."
                            )
                        ],
                        title="About Cost per Net Removal",
                    )
                ],
                style={"fontFamily": "Helvetica", "marginBottom": "15px"},
            ),
            dbc.CardBody(
                [
                    html.Div(
                        id="cost-output",
                        style={
                            "backgroundColor": LIGHT_BLUE,
                            "padding": "15px",
                            "borderRadius": "5px",
                            "fontSize": "18px",
                            "fontWeight": "bold",
                            "textAlign": "center",
                            "color": "black",
                        },
                    ),
                    dcc.Graph(id="cost-removal-plot", style={"height": "500px"}),
                ]
            ),
        ],
        style={"marginBottom": "30px"},
    )


def output_box_style():
    return {
        "backgroundColor": LIGHT_BLUE,
        "border": "2px solid #ccc",
        "borderRadius": "8px",
        "padding": "20px",
        "textAlign": "center",
        "fontSize": "16px",
        "color": "black",
        "fontWeight": "bold",
    }


def get_app_layout():
    return dbc.Container(
        [
            dcc.Store(id="shared-inputs", data={}),
            build_header(),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Div(
                                [
                                    html.H4(
                                        "Plata Lab",
                                        style={
                                            "color": "#007BFF",
                                            "fontWeight": "bold",
                                        },
                                    ),
                                    html.H2(
                                        "Welcome to the Dairy Barn Methane Emissions Calculator",
                                        style={
                                            "fontFamily": "Helvetica",
                                            "color": "black",
                                            "marginBottom": "10px",
                                        },
                                    ),
                                    dcc.Tabs(
                                        id="tabs",
                                        value="tab-home",
                                        children=[
                                            dcc.Tab(
                                                label="Home",
                                                value="tab-home",
                                                style=tab_style(),
                                                selected_style=selected_tab_style(),
                                            ),
                                            dcc.Tab(
                                                label="CH₄ Concentrations",
                                                value="tab-ch4",
                                                style=tab_style(),
                                                selected_style=selected_tab_style(),
                                            ),
                                            dcc.Tab(
                                                label="Feasibility",
                                                value="tab-feasibility",
                                                style=tab_style(last=True),
                                                selected_style=selected_tab_style(),
                                            ),
                                        ],
                                        style={
                                            "marginTop": "10px",
                                            "fontFamily": "Helvetica",
                                            "borderBottom": "1px solid #ccc",
                                            "display": "flex",
                                        },
                                    ),
                                    html.Div(
                                        id="home-description",
                                        style={"marginTop": "20px"},
                                    ),
                                ],
                                style={
                                    "backgroundColor": PANEL_BLUE,
                                    "padding": "20px",
                                    "height": "100vh",
                                    "position": "sticky",
                                    "top": "0",
                                    "overflowY": "auto",
                                    "borderRadius": "8px",
                                },
                            )
                        ],
                        md=3,
                    ),
                    dbc.Col(
                        [
                            html.Div(
                                id="tab-content",
                                style={
                                    "backgroundColor": PANEL_BLUE,
                                    "padding": "60px 60px",
                                    "borderRadius": "8px",
                                    "minHeight": "80vh",
                                    "fontSize": "16px",
                                    "fontFamily": "Helvetica",
                                    "lineHeight": "1.7",
                                    "maxWidth": "1000px",
                                    "margin": "0 auto",
                                },
                            )
                        ],
                        md=9,
                    ),
                ]
            ),
        ],
        fluid=True,
    )


def tab_style(last=False):
    style = {
        "fontSize": "14px",
        "padding": "10px",
        "color": "#007BFF",
        "border": "1px solid transparent",
        "borderBottom": "none",
        "backgroundColor": "transparent",
    }
    if not last:
        style["marginRight"] = "5px"
    return style


def selected_tab_style():
    return {
        "fontSize": "14px",
        "padding": "10px",
        "color": "black",
        "border": "1px solid #ccc",
        "borderBottom": "none",
        "backgroundColor": LIGHT_BLUE,
        "marginRight": "5px",
        "borderTopLeftRadius": "5px",
        "borderTopRightRadius": "5px",
    }


def stat_card(value, label):
    return html.Div(
        [
            html.Div(
                value,
                style={
                    "fontSize": "38px",
                    "fontWeight": "800",
                    "color": "#0b5ed7",
                    "lineHeight": "1",
                    "marginBottom": "10px",
                },
            ),
            html.Div(
                label,
                style={
                    "fontSize": "15px",
                    "fontWeight": "700",
                    "color": "#8a94a6",
                    "lineHeight": "1.35",
                    "whiteSpace": "pre-line",
                },
            ),
        ],
        style={
            "background": "linear-gradient(180deg, #fafbfc 0%, #eef1f4 100%)",
            "border": "1px solid #d7dde5",
            "borderRadius": "16px",
            "padding": "24px 20px",
            "boxShadow": "0 8px 20px rgba(73, 98, 128, 0.08)",
            "height": "100%",
        },
    )


def plot_axis_style(title):
    return dict(
        title=title,
        showgrid=False,
        showline=True,
        linewidth=1.5,
        linecolor="#1f2a44",
        mirror=False,
        ticks="outside",
        ticklen=6,
        tickcolor="#1f2a44",
        minor=dict(
            ticks="outside",
            ticklen=3,
            tickcolor="#1f2a44",
            showgrid=False,
        ),
        zeroline=False,
    )


app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = APP_TITLE
app.layout = get_app_layout()


@app.callback(Output("tab-content", "children"), Input("tabs", "value"))
def render_tab_content(tab):
    if tab == "tab-home":
        return html.Div(
            [
                html.H4("Welcome", style={"fontWeight": "bold", "marginBottom": "20px"}),
                html.P(
                    [
                        html.B(
                            "This dashboard app translates dairy barn operating conditions "
                            "into an interactive feasibility model for thermal catalytic "
                            "methane oxidation. "
                        ),
                        html.B(
                            "Using dry matter intake, herd size, barn volume, and "
                            "ventilation rate as primary inputs, the app estimates "
                            "enteric methane production, converts emissions into expected "
                            "barn methane concentrations, and visualizes how ventilation "
                            "dilutes or concentrates methane under summer and winter "
                            "operating conditions. "
                        ),
                        "The interface links these concentration estimates to the "
                        "feasibility thresholds reported in ",
                        html.A(
                            "Dairy Barn Methane Levels and Feasibility of Thermal Catalytic Oxidation for Net Climate Benefit",
                            href="https://pubs.acs.org/doi/10.1021/acs.est.5c06595",
                            target="_blank",
                            rel="noreferrer",
                        ),
                        ", where methane concentrations in New England dairy barns ranged "
                        "from 2-70 ppm in summer and 2-102 ppm in winter, with reduced "
                        "winter ventilation increasing methane accumulation. The dashboard "
                        "then evaluates whether a given barn scenario is likely to "
                        "support net climate-beneficial oxidation by comparing predicted "
                        "methane concentrations, airflow treatment requirements, reactor "
                        "operating temperature, heat recovery, and energy source. "
                        "Interactive contour plots allow users to identify combinations "
                        "of dry matter intake and air exchange rate that produce methane "
                        "levels above key feasibility thresholds, while cost and energy "
                        "modules show how high barn airflow rates can translate into "
                        "large power requirements, highlighting the practical challenge "
                        "of post-release enteric methane destruction.",
                    ],
                    style={"marginBottom": "28px"},
                ),
                html.Div(
                    [
                        dbc.Row(
                            [
                                dbc.Col(
                                    stat_card(
                                        "30%",
                                        "of Earth's temperature rise is caused by methane",
                                    ),
                                    md=3,
                                ),
                                dbc.Col(
                                    stat_card(
                                        "40%",
                                        "of human-caused methane emissions\nare from the agriculture sector",
                                    ),
                                    md=3,
                                ),
                                dbc.Col(
                                    stat_card(
                                        "265 lbs",
                                        "of methane are emitted by one dairy cow per year",
                                    ),
                                    md=3,
                                ),
                                dbc.Col(
                                    stat_card(
                                        "140 million",
                                        "dairy cows\nglobally",
                                    ),
                                    md=3,
                                ),
                            ],
                            className="g-3",
                        )
                    ],
                    style={"marginBottom": "34px"},
                ),
                html.H4(
                    "Methane is a Potent Greenhouse Gas",
                    style={"fontWeight": "bold", "marginBottom": "20px"},
                ),
                html.P(
                    "Methane is responsible for around 30% of the rise in global "
                    "temperatures since the Industrial Revolution, making it the "
                    "second-largest contributor to human-caused warming after CO2. "
                    "Methane is especially potent because each molecule traps infrared "
                    "radiation very efficiently: over a 20-year period, methane has a "
                    "warming effect roughly 80 times greater than CO2 per unit mass, "
                    "although it remains in the atmosphere for only about a decade, "
                    "meaning emissions cuts can reduce near-term warming relatively "
                    "quickly."
                ),
            ]
        )
    if tab == "tab-ch4":
        return html.Div(
            [
                get_methane_production_section(),
                get_ventilation_section(),
                get_methane_concentration_section(),
            ]
        )
    if tab == "tab-feasibility":
        return html.Div(
            [
                get_breakeven_temperature_section(),
                get_cost_per_net_removal_section(),
            ]
        )
    return html.Div("Tab not found.")


@app.callback(Output("home-description", "children"), Input("tabs", "value"))
def update_home_description(tab):
    if tab == "tab-home":
        return html.P(
            "Methane reductions can influence warming on relatively short timescales. "
            "This app estimates dairy barn methane production, ventilation-driven "
            "airflow, and resulting methane concentrations.",
            style={"fontSize": "14px", "fontFamily": "Helvetica", "color": "#333"},
        )
    if tab == "tab-ch4":
        return html.P(
            "This section explores how dry matter intake levels and air "
            "ventilation rates change the methane levels in dairy barns. "
            "Predicting methane levels based on these known parameters is "
            "important to determine the feasibility of achieving net climate "
            "benefits for many types of methane mitigation technologies.",
            style={"fontSize": "14px", "fontFamily": "Helvetica", "color": "#333"},
        )
    if tab == "tab-feasibility":
        return html.P(
            "This section explores how the variability of methane levels and the "
            "type of energy source changes the feasibility of achieving net climate "
            "benefits from the deployment of thermal catalytic systems.",
            style={"fontSize": "14px", "fontFamily": "Helvetica", "color": "#333"},
        )
    return ""


@app.callback(
    Output("methane-production-plot", "figure"),
    Output("methane-output", "children"),
    Input("dmi", "value"),
    Input("dmi-units", "value"),
)
def update_methane_production_plot(dmi, units):
    if dmi is None or units is None:
        return go.Figure(), ""

    ym = 6.5
    dmi_kg = dmi if units == "kg" else dmi * LBS_TO_KG
    ge_vals = np.linspace(100, 500, 100)
    dmi_vals = ge_vals / GE_PER_KG_DMI
    ch4_low = (ge_vals * (ym - 1) * 365) / (100 * MJ_PER_KG_CH4)
    ch4_high = (ge_vals * (ym + 1) * 365) / (100 * MJ_PER_KG_CH4)
    ge_input = dmi_kg * GE_PER_KG_DMI
    ch4_input = (ge_input * ym * 365) / (100 * MJ_PER_KG_CH4)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dmi_vals,
            y=ch4_low,
            mode="lines",
            name="Ym - 1%",
            line=dict(color="#6BA292"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dmi_vals,
            y=ch4_high,
            mode="lines",
            name="Ym + 1%",
            fill="tonexty",
            line=dict(color="#66B3FF"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[dmi_kg],
            y=[ch4_input],
            mode="markers",
            marker=dict(size=12, color="black"),
            name="Your Input",
        )
    )
    fig.update_layout(
        template="plotly_white",
        title="Methane Production vs DMI",
        font=dict(family="Helvetica"),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("DMI (kg/day)"),
        yaxis=plot_axis_style("CH₄ (kg/year)"),
    )
    return fig, f"Estimated Methane Production: {ch4_input:.1f} kg CH4/year"


@app.callback(
    Output("cow-density-output", "children"),
    Output("cfm-output", "children"),
    Output("cow-density-plot", "figure"),
    Output("air-flow-plot", "figure"),
    Input("num-cows", "value"),
    Input("barn-volume", "value"),
    Input("ach", "value"),
)
def update_ventilation_outputs(n_cows, volume_ft3, ach):
    if not all([n_cows, volume_ft3, ach]) or n_cows == 0:
        return "", "", go.Figure(), go.Figure()

    density = volume_ft3 / n_cows
    cow_cfm = (ach * volume_ft3) / (n_cows * 60)

    x = np.linspace(1, 4000, 500)
    y = np.linspace(100, 5e6, 500)
    x_grid, y_grid = np.meshgrid(x, y)
    density_grid = np.divide(y_grid, x_grid, out=np.zeros_like(y_grid), where=x_grid != 0)

    fig_density = go.Figure(
        data=go.Contour(
            x=x,
            y=y,
            z=density_grid,
            colorscale="RdBu",
            contours=dict(start=0, end=5000, size=250),
            colorbar=dict(title="ft<sup>3</sup>/cow"),
            showscale=True,
        )
    )
    fig_density.add_trace(
        go.Scatter(
            x=[n_cows],
            y=[volume_ft3],
            mode="markers",
            marker=dict(size=10, color="black"),
            name="Your Input",
        )
    )
    fig_density.update_layout(
        font=dict(family="Helvetica"),
        margin=dict(l=40, r=40, t=20, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("Number of Cows"),
        yaxis=plot_axis_style("Barn Volume (ft<sup>3</sup>)"),
    )

    densities = np.linspace(100, 4000, 100)
    blue_low = 4 * densities / 60
    blue_high = 8 * densities / 60
    red_low = 40 * densities / 60
    red_high = 60 * densities / 60

    fig_airflow = go.Figure()
    fig_airflow.add_trace(
        go.Scatter(
            x=np.concatenate([densities, densities[::-1]]),
            y=np.concatenate([blue_high, blue_low[::-1]]),
            fill="toself",
            fillcolor="rgba(0, 0, 255, 0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
        )
    )
    fig_airflow.add_trace(
        go.Scatter(
            x=np.concatenate([densities, densities[::-1]]),
            y=np.concatenate([red_high, red_low[::-1]]),
            fill="toself",
            fillcolor="rgba(255, 0, 0, 0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
        )
    )
    fig_airflow.add_trace(
        go.Scatter(x=densities, y=blue_low, mode="lines", name="4 Air Turnovers", line=dict(color="blue"))
    )
    fig_airflow.add_trace(
        go.Scatter(
            x=densities,
            y=blue_high,
            mode="lines",
            name="8 Air Turnovers",
            line=dict(color="blue", dash="dash"),
        )
    )
    fig_airflow.add_trace(
        go.Scatter(x=densities, y=red_low, mode="lines", name="40 Air Turnovers", line=dict(color="red"))
    )
    fig_airflow.add_trace(
        go.Scatter(
            x=densities,
            y=red_high,
            mode="lines",
            name="60 Air Turnovers",
            line=dict(color="red", dash="dash"),
        )
    )
    fig_airflow.add_trace(
        go.Scatter(
            x=[density],
            y=[cow_cfm],
            mode="markers",
            marker=dict(size=10, color="black"),
            name="Your Input",
        )
    )
    fig_airflow.update_layout(
        font=dict(family="Helvetica"),
        margin=dict(l=40, r=40, t=20, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("Inverse Cow Density (ft<sup>3</sup>/cow)"),
        yaxis=plot_axis_style("Air Flow Rate (CFM/cow)"),
    )

    return f"{density:,.0f} ft³/cow", f"{cow_cfm:,.0f} CFM/cow", fig_density, fig_airflow


@app.callback(
    Output("ch4-concentration-plot", "figure"),
    Output("ch4-prod-display", "children"),
    Output("cfm-conc-display", "children"),
    Output("ch4-ppm-display", "children"),
    Input("dmi", "value"),
    Input("dmi-units", "value"),
    Input("ach", "value"),
    Input("num-cows", "value"),
    Input("barn-volume", "value"),
    Input("methane-output", "children"),
)
def update_ch4_concentration_plot(dmi, dmi_units, ach, n_cows, volume_ft3, methane_output):
    if not all([dmi, dmi_units, ach, n_cows, volume_ft3, methane_output]):
        return go.Figure(), "", "", ""

    match = re.search(r"([\d.]+)", methane_output)
    if not match:
        return go.Figure(), "", "", "Error: Could not parse CH4 production"

    ch4_kg_per_year = float(match.group(1))
    ch4_mol_per_year = ch4_kg_per_year / MM_CH4

    cfm_total = (ach * volume_ft3) / 60
    cfm_per_cow = cfm_total / n_cows
    air_m3_per_year = cfm_per_cow * MINUTES_PER_YEAR * FT3_TO_M3
    air_mol_per_year = air_m3_per_year * GAS_VOL
    ch4_ppm = (ch4_mol_per_year / air_mol_per_year) * 1e6

    ch4_prod_range = np.arange(0, 300.5, 2.0)
    ch4_mol_range = ch4_prod_range / MM_CH4
    airflow_range = np.arange(10, 2501, 10)
    airflow_m3_yr = airflow_range * MINUTES_PER_YEAR * FT3_TO_M3
    airflow_mol_yr = airflow_m3_yr * GAS_VOL

    conc_grid = np.zeros((len(airflow_range), len(ch4_prod_range)))
    for i, prod in enumerate(ch4_mol_range):
        for j, air in enumerate(airflow_mol_yr):
            conc_grid[j, i] = (prod / air) * 1e6

    fig = go.Figure(
        data=go.Contour(
            z=conc_grid,
            x=ch4_prod_range,
            y=airflow_range,
            colorscale="plasma",
            zauto=False,
            zmin=0,
            zmax=100,
            contours=dict(coloring="heatmap", showlabels=False, start=0, end=100),
            colorbar=dict(title="CH4 (ppm)"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[ch4_kg_per_year],
            y=[cfm_per_cow],
            mode="markers+text",
            marker=dict(size=12, color="white"),
            text=[f"{ch4_ppm:.1f} ppm"],
            textposition="top center",
            textfont=dict(color="white"),
            name="Your Input",
        )
    )
    fig.update_layout(
        title="Estimated CH4 Concentration (ppm)",
        font=dict(family="Helvetica"),
        template="plotly_white",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("CH₄ Production (kg/head/year)") | dict(range=[0, 320]),
        yaxis=plot_axis_style("Air Flow Rate (CFM/cow)") | dict(range=[0, 2600]),
    )

    return (
        fig,
        f"CH4 Production: {ch4_kg_per_year:.1f} kg/head/year",
        f"Air Flow: {cfm_per_cow:.0f} CFM/cow",
        f"Estimated CH4 Concentration: {ch4_ppm:.1f} ppm",
    )


@app.callback(
    Output("bkt-plot", "figure"),
    Output("breakeven-output", "children"),
    Input("breakeven-ch4", "value"),
    Input("breakeven-hx", "value"),
    Input("breakeven-energy", "value"),
    Input("breakeven-gwp", "value"),
)
def update_breakeven_plot(ch4_ppm, hx_eff_percent, energy_source, gwp_label):
    if None in (ch4_ppm, hx_eff_percent, energy_source, gwp_label):
        return go.Figure(), ""

    gwp_value = int(gwp_label) if not isinstance(gwp_label, str) else int(re.search(r"(\d+)", gwp_label).group(1))
    hx_eff = min(hx_eff_percent / 100.0, 0.999)

    c = np.logspace(np.log10(2), np.log10(200), 200)
    energy_emission_map = {
        "Wind": 13 / 1000,
        "Solar": 43 / 1000,
        "Grid": 376 / 1000,
        "Natural Gas": 198 / 1000,
    }
    e_em = energy_emission_map.get(energy_source, 43 / 1000)

    temp = 293
    mm_air = 0.029
    mm_ch4 = 0.016
    mm_co2 = 0.044
    air_cp = 1006
    kwh_per_j = 1 / 3.6e6

    mol_density = P / (R * temp)
    air_mass_density = mol_density * mm_air
    air_cp_vol = air_cp * air_mass_density
    s_heat = air_cp_vol * kwh_per_j
    ch4_mol_density_ppm = mol_density / 1e6
    h_ch4 = ch4_mol_density_ppm * mm_ch4
    h_co2 = ch4_mol_density_ppm * mm_co2

    methane_chem_eng = 802340
    methane_chem_eng_vol = methane_chem_eng * ch4_mol_density_ppm
    t_ch4 = methane_chem_eng_vol / air_cp_vol
    t_amb = 20

    d_t = (c * (h_ch4 * gwp_value - h_co2)) / (s_heat * e_em * (1 - hx_eff))
    t_break = t_amb + d_t + (c * t_ch4) / (1 - hx_eff)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=c,
            y=t_break,
            mode="lines",
            name="Breakeven Temperature",
            line=dict(color="firebrick", width=3),
        )
    )
    t_user = np.interp(ch4_ppm, c, t_break)
    fig.add_trace(
        go.Scatter(
            x=[ch4_ppm],
            y=[t_user],
            mode="markers+text",
            marker=dict(size=10, color="black"),
            text=[f"{t_user:.0f} C"],
            textposition="top center",
            name="Your Input",
        )
    )
    fig.update_layout(
        title="Breakeven Reaction Temperature vs Methane Concentration",
        template="plotly_white",
        font=dict(family="Helvetica"),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("Methane Concentration (ppm)") | dict(range=[2, 200]),
        yaxis=plot_axis_style("Breakeven Temperature (C)") | dict(range=[-100, 1000]),
    )
    return fig, f"Breakeven Reaction Temperature: {t_user:.1f} C"


@app.callback(
    Output("cost-removal-plot", "figure"),
    Output("cost-output", "children"),
    Input("breakeven-ch4", "value"),
    Input("breakeven-hx", "value"),
    Input("breakeven-energy", "value"),
    Input("breakeven-gwp", "value"),
)
def update_cost_per_net_removal_plot(ch4_ppm, hx_eff_percent, energy_source, gwp_label):
    if not all([ch4_ppm, hx_eff_percent, energy_source, gwp_label]):
        return go.Figure(), ""

    gwp = int(gwp_label) if not isinstance(gwp_label, str) else int(re.search(r"(\d+)", gwp_label).group(1))
    hx = hx_eff_percent / 100.0
    temp = 293
    mm_air = 0.029
    mm_ch4 = 0.016
    methane_ppm = np.logspace(np.log10(1.9), np.log10(600), 410)
    reaction_temps = temp + np.array([200, 400, 600])

    e_in_cost_sources = {"Solar": 0.05, "Wind": 0.05, "Grid": 0.05, "Natural Gas": 0.01, "Biogas": 0.21}
    e_in_em_int_sources = {"Solar": 43, "Wind": 10, "Grid": 373, "Natural Gas": 198, "Biogas": -1080}
    e_in_cost = e_in_cost_sources.get(energy_source, 0.05)
    e_in_em_int = e_in_em_int_sources.get(energy_source, 43) / 1e6

    air_molar_density = P / (R * temp)
    methane_molar_density = (methane_ppm / 1e6) * air_molar_density
    methane_tonm3 = methane_molar_density * mm_ch4 / 1e6
    co2_tonm3 = methane_tonm3 * 2.75
    t_ch4 = 0.0275 * methane_ppm
    s_heat = 3.3708e-4
    output_neg_emissions = methane_tonm3 * gwp

    fig = go.Figure()
    for reaction_temp in reaction_temps:
        e_in = (reaction_temp - temp - t_ch4) * (1 - hx) * s_heat
        pos_emissions = (e_in * e_in_em_int) + co2_tonm3
        net_emissions = output_neg_emissions - pos_emissions
        with np.errstate(divide="ignore", invalid="ignore"):
            cost_per_tco2e = np.where(net_emissions > 0, e_in / net_emissions * e_in_cost, np.nan)
        fig.add_trace(
            go.Scatter(
                x=methane_ppm,
                y=cost_per_tco2e,
                mode="lines",
                name=f"{reaction_temp - temp:.0f} C",
                line=dict(width=2),
            )
        )

    user_temp = reaction_temps[1]
    e_user = (user_temp - temp - 0.0275 * ch4_ppm) * (1 - hx) * s_heat
    pos_em_user = (e_user * e_in_em_int) + (2.75 * mm_ch4 * ch4_ppm * air_molar_density / 1e6)
    net_em_user = (mm_ch4 * ch4_ppm * air_molar_density / 1e6) * gwp - pos_em_user
    cost_user = e_user / net_em_user * e_in_cost if net_em_user > 0 else np.nan

    fig.add_trace(
        go.Scatter(
            x=[ch4_ppm],
            y=[cost_user],
            mode="markers+text",
            text=[f"${cost_user:.0f}/tCO2e"],
            textposition="top center",
            marker=dict(size=10, color="black"),
            name="Your Input",
        )
    )
    fig.update_layout(
        title="Cost per Net Removal vs CH4 Concentration",
        template="plotly_white",
        font=dict(family="Helvetica"),
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=plot_axis_style("Methane Concentration (ppm)") | dict(range=[2, 200]),
        yaxis=plot_axis_style("Cost per tCO2e Removed ($)") | dict(range=[0, 1000]),
    )
    cost_text = "Unavailable at current assumptions" if np.isnan(cost_user) else f"Cost per Net CO2e Removed: ${cost_user:.1f} /tCO2e"
    return fig, cost_text


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8051)
