import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import joblib
import plotly.express as px
from streamlit_option_menu import option_menu
from datetime import datetime
import random

# --- Global Config ---
st.set_page_config(page_title="Traffic Risk Analytics", page_icon="🚦", layout="wide")

# --- Styling & CSS ---
st.markdown("""
    <style>
    .stApp { background-color: #0B0E14; color: #FAFAFA; }
    h1, h2, h3 { color: #00FF88 !important; font-family: 'Inter', sans-serif; font-weight: 700; letter-spacing: -0.5px;}
    hr { border-top: 1px solid rgba(255, 255, 255, 0.1); }
    [data-testid="stSidebar"] { background-color: #121620; border-right: 1px solid rgba(255,255,255,0.05); }
    
    .glow-text { text-shadow: 0 0 10px rgba(0, 255, 136, 0.6); color: #00FF88; }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(30,41,59,0.7) 0%, rgba(15,23,42,0.9) 100%);
        border: 1px solid rgba(0, 255, 136, 0.2);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(0, 255, 136, 0.1);
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease;
        margin-bottom: 1rem;
    }
    .metric-card:hover { transform: translateY(-5px); box-shadow: 0 12px 40px 0 rgba(0, 255, 136, 0.2); }
    .m-value { font-size: 2.5rem; font-weight: 800; color: #00FF88; margin: 0; line-height: 1.2;}
    .m-label { font-size: 1rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 1px; margin-top: 5px;}
    .m-alert { font-size: 2.5rem; font-weight: 800; color: #FF3366; margin: 0; line-height: 1.2; text-shadow: 0 0 15px rgba(255, 51, 102, 0.4);}
    
    .live-bar {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 12px;
        padding: 15px 25px;
        color: white;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 20px rgba(0, 242, 254, 0.3);
        margin-bottom: 2rem;
    }
    .live-item { font-size: 1.2rem; font-weight: 600; display: flex; align-items: center; gap: 10px;}
    .live-item span { font-size: 1.5rem; }
    
    /* Sidebar Links styling for Option menu */
    .nav-link { font-family: 'Inter', sans-serif !important; }
    </style>
""", unsafe_allow_html=True)

def load_model():
    model = joblib.load('traffic_risk_model.pkl')
    risk_mapping = joblib.load('risk_mapping.pkl')
    return model, risk_mapping

@st.cache_data
def load_data():
    return pd.read_csv('traffic_data.csv')

try:
    model, risk_mapping = load_model()
    raw_data = load_data()
except Exception as e:
    st.error("Model or data not found. Please run scripts.")
    st.stop()

base_lat = 18.5204
base_lon = 73.8567

# --- Sidebar Navigation & Config ---
st.sidebar.markdown("<br>", unsafe_allow_html=True)

with st.sidebar:
    menu_selection = option_menu(
        menu_title=None,
        options=["Dashboard Overview", "Live Traffic Map", "Alert System", "Traffic Analytics", "Target Area Congestion", "Raw Data"],
        icons=["bar-chart-fill", "map", "exclamation-triangle-fill", "graph-up", "geo-alt", "database"],
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#A0AEC0", "font-size": "18px"},
            "nav-link": {
                "font-size": "15px", "text-align": "left", "margin": "0px", 
                "color": "#FAFAFA", "padding": "15px", "border-radius": "0px",
                "font-family": "Inter, sans-serif"
            },
            "nav-link-selected": {
                "background-color": "#282E3F", "border-left": "5px solid #6366F1", 
                "color": "white", "font-weight": "600"
            },
        }
    )

st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='color:white;'>Environment Filters</h3>", unsafe_allow_html=True)

month_name = st.sidebar.selectbox("📅 Select Month", options=['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], index=datetime.now().month - 1)
month_map = {name: i+1 for i, name in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'])}
month_num = month_map[month_name]

hour = st.sidebar.slider("⏰ Hour", 0, 23, datetime.now().hour)
day_of_week = st.sidebar.selectbox("🗓️ Day of Week", options=[0, 1, 2, 3, 4, 5, 6], index=datetime.now().weekday(), format_func=lambda x: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][x])

# --- Header ---
st.markdown("<h1 class='glow-text'>🚦 Risk-Aware Traffic Analytics</h1>", unsafe_allow_html=True)

# --- Live Conditions ---
now = datetime.now()
current_time = now.strftime("%I:%M %p")
current_date = now.strftime("%A, %b %d, %Y")

weathers = [
    ("☀️", "32°C", "Sunny & Clear"), ("🌤️", "29°C", "Partly Cloudy"), 
    ("☁️", "26°C", "Overcast"), ("🌧️", "24°C", "Light Rain"), ("⛈️", "22°C", "Thunderstorms")
]
w_icon, w_temp, w_cond = random.choice(weathers) if hour > 6 and hour < 19 else [("🌙", "24°C", "Clear Night"), ("☁️", "22°C", "Cloudy Night")][random.randint(0,1)]

st.markdown(f"""
    <div class="live-bar">
        <div class="live-item"><span>🕒</span> {current_time}</div>
        <div class="live-item"><span>📅</span> {current_date}</div>
        <div class="live-item"><span>{w_icon}</span> {w_temp} | {w_cond}</div>
        <div class="live-item"><span>📍</span> Pune, Maharashtra</div>
    </div>
""", unsafe_allow_html=True)

# --- Top Level Metrics (Global) ---
month_data = raw_data[raw_data['month_num'] == month_num]
total_violations = len(month_data)
accidents = month_data['is_accident'].sum()

lats = [base_lat + (i * 0.02) for i in range(-5, 6)]
lons = [base_lon + (i * 0.02) for i in range(-5, 6)]
grid_points = [{'hour': hour, 'day_of_week': day_of_week, 'month_num': month_num, 'latitude': lat, 'longitude': lon} for lat in lats for lon in lons]

df_predict = pd.DataFrame(grid_points)
predictions = model.predict(df_predict)
probabilities = model.predict_proba(df_predict)
df_predict['risk_level_id'] = predictions
df_predict['risk_level'] = df_predict['risk_level_id'].map(risk_mapping)
df_predict['confidence'] = probabilities.max(axis=1)

high_risk_now = len(df_predict[df_predict['risk_level'] == 'High'])

st.markdown(f"""
    <div style='display: flex; gap: 20px;'>
        <div style='flex: 1;' class='metric-card'>
            <p class='m-value'>{total_violations:,}</p>
            <p class='m-label'>Monthly Violations</p>
        </div>
        <div style='flex: 1;' class='metric-card' style='border-color: rgba(255, 51, 102, 0.4); box-shadow: 0 8px 32px 0 rgba(255, 51, 102, 0.15);'>
            <p class='m-alert'>{accidents:,}</p>
            <p class='m-label' style='color: #FF3366;'>Severe Accidents</p>
        </div>
        <div style='flex: 1;' class='metric-card'>
            <p class='m-value'>{high_risk_now}</p>
            <p class='m-label'>Active High-Risk Zones</p>
        </div>
        <div style='flex: 1;' class='metric-card' style='background: linear-gradient(135deg, rgba(0, 255, 136, 0.2) 0%, rgba(15,23,42,0.9) 100%);'>
            <p class='m-value'>12</p>
            <p class='m-label' style='color:#FFF;'>Patrol Units Active</p>
        </div>
    </div>
""", unsafe_allow_html=True)

# --- Section Rendering ---

color_map = {'Low': '#00FF88', 'Medium': '#FFD700', 'High': '#FF3366'}

if menu_selection == "Dashboard Overview":
    st.subheader(f"Global Traffic Overview: {month_name}, {hour}:00")
    st.markdown("A complete, unobstructed view of the current city-wide traffic simulation.")
    m = folium.Map(location=[base_lat, base_lon], zoom_start=12, tiles='CartoDB dark_matter')
    for idx, row in df_predict.iterrows():
        if row['risk_level'] != 'Low': 
            color = color_map.get(row['risk_level'], '#FFF')
            folium.CircleMarker(
                location=(row['latitude'], row['longitude']),
                radius=14 * row['confidence'], 
                color=color, fill=True, fill_color=color, fill_opacity=row['confidence'], weight=2,
                tooltip=f"<b style='color:black;'>Risk:</b> <span style='color:black;'>{row['risk_level']}</span><br><b style='color:black;'>Confidence:</b> <span style='color:black;'>{row['confidence']:.0%}</span>"
            ).add_to(m)
    st_folium(m, width=1200, height=600, returned_objects=[])

elif menu_selection == "Live Traffic Map":
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader(f"Global Risk Map & Radar")
        m = folium.Map(location=[base_lat, base_lon], zoom_start=12, tiles='CartoDB dark_matter')
        for idx, row in df_predict.iterrows():
            if row['risk_level'] != 'Low': 
                color = color_map.get(row['risk_level'], '#FFF')
                folium.CircleMarker(
                    location=(row['latitude'], row['longitude']),
                    radius=14 * row['confidence'], 
                    color=color, fill=True, fill_color=color, fill_opacity=row['confidence'], weight=2,
                    tooltip=f"<b style='color:black;'>Risk:</b> <span style='color:black;'>{row['risk_level']}</span><br><b style='color:black;'>Confidence:</b> <span style='color:black;'>{row['confidence']:.0%}</span>"
                ).add_to(m)
        st_folium(m, width=850, height=500, returned_objects=[])

    with col2:
        st.subheader("Actionable Intelligence")
        high_risk_zones = df_predict[(df_predict['risk_level'] == 'High') & (df_predict['confidence'] > 0.6)]
        
        if len(high_risk_zones) > 0:
            st.error(f"🔴 **{len(high_risk_zones)} Critical Zones**")
            top_zones = high_risk_zones.sort_values(by='confidence', ascending=False).head(4)
            for idx, zone in top_zones.iterrows():
                with st.expander(f"📍 Route [{zone['latitude']:.3f}, {zone['longitude']:.3f}]"):
                    st.write(f"**Action:** Dispatch patrol immediately.")
                    st.progress(float(zone['confidence']), text=f"AI Conf: {zone['confidence']:.0%}")
        else:
            st.success("🟢 **No critical zones currently.**")

elif menu_selection == "Alert System":
    st.subheader("🚨 Severe Incident Feed")
    alerts_data = raw_data[(raw_data['is_accident'] == 1) & (raw_data['month_num'] == month_num)]
    if len(alerts_data) > 0:
        st.warning(f"Displaying **{len(alerts_data)}** historical critical incidents.")
        m_alerts = folium.Map(location=[base_lat, base_lon], zoom_start=12, tiles='CartoDB dark_matter')
        for idx, row in alerts_data.iterrows():
            folium.Marker(
                location=[row['latitude'], row['longitude']],
                popup=f"<b style='color:black'>{row['incident_type']}</b>",
                icon=folium.Icon(color="red", icon="warning-sign")
            ).add_to(m_alerts)
        st_folium(m_alerts, width=1200, height=400, returned_objects=[])
        st.dataframe(alerts_data[['timestamp', 'latitude', 'longitude', 'incident_type', 'computed_risk_score']].sort_values(by='timestamp', ascending=False), use_container_width=True)

elif menu_selection == "Traffic Analytics":
    st.subheader("📈 Temporal Analytics")
    monthly_counts = raw_data['month'].value_counts().reset_index()
    monthly_counts.columns = ['Month', 'Total Violations']
    month_order = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    monthly_counts['Month'] = pd.Categorical(monthly_counts['Month'], categories=month_order, ordered=True)
    monthly_counts = monthly_counts.sort_values('Month')
    
    fig1 = px.area(monthly_counts, x='Month', y='Total Violations', title='Annual Violation Trend', template='plotly_dark', color_discrete_sequence=['#00FF88'])
    fig1.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig1, use_container_width=True)
    
    col_v1, col_v2 = st.columns(2)
    with col_v1:
        incident_counts = raw_data['incident_type'].value_counts().reset_index()
        incident_counts.columns = ['Incident Type', 'Count']
        fig2 = px.pie(incident_counts, values='Count', names='Incident Type', title='Violation Types', template='plotly_dark', hole=0.5, color_discrete_sequence=px.colors.sequential.Tealgrn)
        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)
        
    with col_v2:
        month_data = raw_data[raw_data['month_num'] == month_num]
        risk_counts = month_data['risk_level'].value_counts().reset_index()
        risk_counts.columns = ['Risk Level', 'Count']
        fig3 = px.bar(risk_counts, x='Risk Level', y='Count', title=f'Risk Distribution', color='Risk Level', color_discrete_map={'Low': '#00FF88', 'Medium': '#FFD700', 'High': '#FF3366'}, template='plotly_dark')
        fig3.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)

elif menu_selection == "Raw Data":
    st.dataframe(raw_data, use_container_width=True)

elif menu_selection == "Target Area Congestion":
    st.subheader("📍 Target Area Network")
    st.markdown("Hyper-local active congestion tracker.")
    
    pune_areas = {
        "Hinjewadi IT Park": (18.5913, 73.7389), "Koregaon Park": (18.5362, 73.8939), "Viman Nagar": (18.5679, 73.9143),
        "Kothrud": (18.5074, 73.8077), "Shivaji Nagar": (18.5308, 73.8475), "Magarpatta": (18.5126, 73.9255)
    }
    selected_area = st.selectbox("Select Target Area", list(pune_areas.keys()))
    area_lat, area_lon = pune_areas[selected_area]

    area_pred_df = pd.DataFrame([{'hour': hour, 'day_of_week': day_of_week, 'month_num': month_num, 'latitude': area_lat, 'longitude': area_lon}])
    area_risk_id = model.predict(area_pred_df)[0]
    area_risk = risk_mapping[area_risk_id]

    congestion_text = {'Low': 'Smooth (Green Zone)', 'Medium': 'Moderate Traffic', 'High': 'Severe Congestion'}[area_risk]
    area_color = {'Low': '#00FF88', 'Medium': '#FFD700', 'High': '#FF3366'}[area_risk]
    
    st.markdown(f"""
        <div class='metric-card' style='border-color: {area_color}; box-shadow: 0 0 20px {area_color}40; margin-bottom: 30px;'>
            <h2 style='color: {area_color} !important;'>{congestion_text}</h2>
            <p>Area: <b>{selected_area}</b> | Simulation Time: <b>{hour}:00</b></p>
        </div>
    """, unsafe_allow_html=True)
    
    m_side = folium.Map(location=[area_lat, area_lon], zoom_start=15, tiles='CartoDB dark_matter', control_scale=False)
    folium.CircleMarker(location=(area_lat, area_lon), radius=50, color=area_color, fill=True, fill_color=area_color, fill_opacity=0.3).add_to(m_side)
    folium.Marker(location=[area_lat, area_lon], popup=f"<b style='color:black'>{selected_area}</b>", icon=folium.Icon(color="red" if area_risk=='High' else ("orange" if area_risk=='Medium' else "green"))).add_to(m_side)
    st_folium(m_side, width=1200, height=450, returned_objects=[])
