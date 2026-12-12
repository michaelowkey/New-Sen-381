import os
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, "Group12_Solar_Dataset_Cleaned.csv")
df = pd.read_csv(DATA_FILE, parse_dates=["Date"])
df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month
df["MonthName"] = df["Date"].dt.strftime("%b")

rainy_months = {
    "Abuja":[5,6,7,8,9,10], "Bauchi":[5,6,7,8,9,10], "Jos":[5,6,7,8,9,10],
    "Kano":[5,6,7,8,9], "Maiduguri":[5,6,7,8,9], "Sokoto":[5,6,7,8,9],
    "Lagos":[4,5,6,7,8,9,10], "Ibadan":[4,5,6,7,8,9,10],
    "Enugu":[4,5,6,7,8,9,10], "Port Harcourt":[4,5,6,7,8,9,10]
}
df["Season"] = df.apply(lambda r: "Rainy Season" if r["Month"] in rainy_months[r["City"]] else "Dry Season", axis=1)
df["Harmattan_Period"] = df["Month"].apply(lambda m: "Harmattan" if m in [11,12,1,2] else "Non-Harmattan")

cities = sorted(df["City"].unique())
years = sorted(df["Year"].unique())
radiation_col = "ALLSKY_SFC_SW_DWN"

app = Dash(__name__, title="Group 12 Nigerian Solar Potential Monitor")
server = app.server

def card(title, value, note):
    return html.Div([
        html.Div(title, style={"fontSize":"13px","color":"#52616b"}),
        html.Div(value, style={"fontSize":"26px","fontWeight":"700","color":"#123b35"}),
        html.Div(note, style={"fontSize":"11px","color":"#6b7280"})
    ], style={"background":"white","padding":"18px","borderRadius":"12px","boxShadow":"0 1px 5px #d8e0e0","flex":"1","minWidth":"150px"})

app.layout = html.Div([
    html.Div([
        html.H1("Nigerian Solar Potential Monitor", style={"marginBottom":"5px"}),
        html.Div("Group 12 | SEN 381 | NASA POWER data | 2015–2025", style={"opacity":".85"})
    ], style={"background":"#123b35","color":"white","padding":"24px 30px","borderRadius":"14px"}),
    html.Div([
        card("Observations", f"{len(df):,}", "Cleaned daily records"),
        card("Cities", str(df["City"].nunique()), "Selected Nigerian cities"),
        card("Highest city average", f"{df.groupby('City')[radiation_col].mean().max():.3f}", "kWh/m²/day"),
        card("Temperature correlation", f"{df[radiation_col].corr(df['T2M']):.3f}", "Pearson correlation")
    ], style={"display":"flex","gap":"12px","flexWrap":"wrap","margin":"18px 0"}),
    html.Div([
        html.Div([html.Label("Select city"), dcc.Dropdown(
            id="city-filter", options=[{"label":"All cities","value":"All"}]+[{"label":c,"value":c} for c in cities],
            value="All", clearable=False
        )], style={"flex":"2","minWidth":"220px"}),
        html.Div([html.Label("Select year range"), dcc.RangeSlider(
            id="year-filter", min=min(years), max=max(years), step=1,
            value=[min(years),max(years)], marks={int(y): str(y) for y in years}
        )], style={"flex":"3","minWidth":"300px","padding":"0 12px"})
    ], style={"display":"flex","gap":"20px","background":"white","padding":"18px","borderRadius":"12px","flexWrap":"wrap"}),
    html.Div(id="finding-summary", style={"margin":"18px 0","padding":"15px","background":"#eaf4ef","borderRadius":"10px"}),
    html.Div([
        html.Div([dcc.Graph(id="monthly-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"}),
        html.Div([dcc.Graph(id="city-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"}),
        html.Div([dcc.Graph(id="season-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"}),
        html.Div([dcc.Graph(id="harmattan-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"}),
        html.Div([dcc.Graph(id="annual-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"}),
        html.Div([dcc.Graph(id="temperature-chart")], style={"background":"white","padding":"8px","borderRadius":"12px"})
    ], style={"display":"grid","gridTemplateColumns":"repeat(auto-fit,minmax(360px,1fr))","gap":"14px","marginTop":"16px"}),
    html.Div("Source: NASA POWER. Seasonal and Harmattan categories use the simplified month definitions documented in the Group 12 EDA notebook.",
             style={"fontSize":"12px","color":"#5b6470","marginTop":"20px"})
], style={"maxWidth":"1250px","margin":"auto","padding":"22px","fontFamily":"Arial, sans-serif","background":"#f3f6f5","minHeight":"100vh"})

@app.callback(
    Output("finding-summary","children"),
    Output("monthly-chart","figure"),
    Output("city-chart","figure"),
    Output("season-chart","figure"),
    Output("harmattan-chart","figure"),
    Output("annual-chart","figure"),
    Output("temperature-chart","figure"),
    Input("city-filter","value"),
    Input("year-filter","value")
)
def update_dashboard(city, year_range):
    selected = df[df["Year"].between(year_range[0], year_range[1])].copy()
    if city != "All":
        selected = selected[selected["City"] == city]
    if selected.empty:
        empty = px.scatter(title="No records for this selection")
        return "No records match the selected filters.", empty, empty, empty, empty, empty, empty

    city_means = selected.groupby("City")[radiation_col].mean().sort_values(ascending=False)
    high_city, low_city = city_means.index[0], city_means.index[-1]
    summary = html.Div([
        html.Strong("Key finding: "),
        f"{high_city} has the highest average in the selected data ({city_means.iloc[0]:.3f} kWh/m²/day), ",
        f"while {low_city} has the lowest ({city_means.iloc[-1]:.3f} kWh/m²/day)."
    ])

    mon = selected.groupby(["Month","City"],as_index=False)[radiation_col].mean()
    mon["MonthName"] = pd.to_datetime(mon["Month"],format="%m").dt.strftime("%b")
    f1=px.line(mon,x="MonthName",y=radiation_col,color="City",markers=True,title="Monthly average solar radiation")
    city_data=selected.groupby("City",as_index=False)[radiation_col].mean().sort_values(radiation_col,ascending=True)
    f2=px.bar(city_data,x=radiation_col,y="City",orientation="h",title="Average solar radiation by city")
    seas=selected.groupby(["City","Season"],as_index=False)[radiation_col].mean()
    f3=px.bar(seas,x="City",y=radiation_col,color="Season",barmode="group",title="Rainy vs dry season")
    harm=selected.groupby(["City","Harmattan_Period"],as_index=False)[radiation_col].mean()
    f4=px.bar(harm,x="City",y=radiation_col,color="Harmattan_Period",barmode="group",title="Harmattan vs non-Harmattan")
    ann=selected.groupby(["Year","City"],as_index=False)[radiation_col].mean()
    f5=px.line(ann,x="Year",y=radiation_col,color="City",markers=True,title="Annual solar radiation trend")
    f6=px.scatter(selected.sample(min(2500,len(selected)),random_state=42),x="T2M",y=radiation_col,
                  opacity=.45,trendline="ols",title="Temperature and solar radiation")
    for fig in [f1,f2,f3,f4,f5,f6]:
        fig.update_layout(margin=dict(l=25,r=15,t=55,b=30),legend_title_text="")
    return summary,f1,f2,f3,f4,f5,f6

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
