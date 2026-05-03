import streamlit as st
import pickle
import pandas as pd
import requests
from streamlit_lottie import st_lottie
from fpdf import FPDF
import base64

# ---------------- 1. PAGE SETUP ----------------
st.set_page_config(layout="wide", page_title="Crop Intelligence AI")

if "history" not in st.session_state:
    st.session_state.history = []

def load_lottieurl(url):
    try:
        r = requests.get(url, timeout=5)
        return r.json() if r.status_code == 200 else None
    except:
        return None

lottie_plant = load_lottieurl("https://lottie.host/5a70a6ee-25c9-4e0d-8017-538047263716/7R7y9y8Y9e.json") # Placeholder Lottie

# ---------------- 2. DECORATED CSS (FIXED LABELS) ----------------
st.markdown("""
<style>
    /* Force the main background to white */
    .stApp { background-color: #B2BEB5; }
    
    /* 1. FORCE LABELS TO BE BLACK */
    /* This targets the specific Streamlit label container */
    div[data-testid="stWidgetLabel"] {
        color: #000000 !important;
        font-size: 30px !important;
        font-weight: 800 !important;
    }
    /* This targets the text inside the label */
    div[data-testid="stWidgetLabel"] p {
        color: black !important;
    }

    /* 2. STYLE THE INPUT BOXES (Dark Grey with White Text) */
    .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
        background-color: #262730 !important;
        color: white !important;
        border-radius: 8px;
        border: 1px solid #444;
    }
    /* Fix text color inside the input box */
    .stNumberInput input { color: white !important; }
    
    /* 3. BUTTON STYLING */
    .stButton button {
        background: linear-gradient(135deg, #ffaa80, #ff8c66) !important;
        color: white !important;
        font-weight: bold !important;
        border-radius: 10px !important;
        border: none !important;
        padding: 10px 25px !important;
    }
    
    /* 4. HIDE STREAMLIT MENU (Optional, makes it look like a real app) */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------- 3. LOAD DATA & MODELS ----------------
try:
    model = pickle.load(open('dtr.pkl', 'rb'))
    preprocessor = pickle.load(open('preprocessor.pkl', 'rb'))
    data = pd.read_csv("yield_df.csv")
except FileNotFoundError:
    st.error("⚠️ Critical Error: Model files (dtr.pkl, preprocessor.pkl) or Data (yield_df.csv) not found.")
    st.stop()

# ---------------- 4. HELPER FUNCTIONS ----------------

def generate_pdf(inputs, prediction, best_crop, advice):
    """Generates a PDF report for the user."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Crop Intelligence Report", ln=True, align='C')
    
    pdf.set_font("Arial", size=12)
    pdf.ln(10)
    pdf.cell(200, 10, txt=f"Date Generated: {pd.Timestamp.now().strftime('%Y-%m-%d')}", ln=True)
    pdf.ln(10)
    
    # Inputs Table
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(200, 10, txt="1. Farm Conditions", ln=True)
    pdf.set_font("Arial", size=12)
    for key, value in inputs.items():
        pdf.cell(200, 8, txt=f"{key}: {value}", ln=True)
        
    pdf.ln(10)
    
    # Results
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(200, 10, txt="2. Prediction Results", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Predicted Yield: {prediction} tons/hectare", ln=True)
    pdf.cell(200, 10, txt=f"Recommendation: {best_crop}", ln=True)
    
    # Output
    return pdf.output(dest='S').encode('latin-1')

def predict_yield(year, rain, pest, temp, area, crop):
    """Helper to run a single prediction"""
    input_df = pd.DataFrame([[year, rain, pest, temp, area, crop]], 
                          columns=['Year','average_rain_fall_mm_per_year','pesticides_tonnes','avg_temp','Area','Item'])
    processed = preprocessor.transform(input_df)
    pred = model.predict(processed)[0]
    return round(pred / 10000, 2) # Convert to tons/ha

# ---------------- 5. UI LAYOUT ----------------

# Hero Section
st.markdown('<div style="padding: 40px; background: linear-gradient(to right, #2e7d32, #4caf50); border-radius: 20px; color: white; text-align: center; margin-bottom: 30px;"><h1>🌾 Agritech  Dashboard</h1><p>Yield Prediction • Crop Optimization • Scenario Analysis</p></div>', unsafe_allow_html=True)

# Input Section
with st.container():
    c1, c2, c3 = st.columns([1, 1, 0.8])
    with c1:
        year = st.number_input("📅 Year", 1990, 2030, 2024)
        rain = st.number_input("💧 Rainfall (mm)", value=1200.0, step=50.0)
        pesticides = st.number_input("🧪 Pesticides (tonnes)", value=20.0, step=1.0)
    with c2:
        temp = st.number_input("🌡️ Temperature (°C)", value=28.0, step=0.5)
        area = st.selectbox("🌍 Region / Area", sorted(data['Area'].unique()))
        item = st.selectbox("🌱 Crop Type", sorted(data['Item'].unique()))
    with c3:
        if lottie_plant: st_lottie(lottie_plant, height=220, key="main_anim")

    predict_btn = st.button("🚀 Analyze & Generate Report", use_container_width=True)

# ---------------- 6. CORE LOGIC ----------------
if predict_btn:
    # A. Main Prediction
    current_yield = predict_yield(year, rain, pesticides, temp, area, item)
    
    # Health Logic
    if current_yield > 4: health_status, health_color = "Excellent 🌟", "#2e7d32"
    elif current_yield > 2: health_status, health_color = "Moderate ⚠️", "#fbc02d"
    else: health_status, health_color = "Critical 🛑", "#c62828"

    # B. Crop Recommendation (The "Reverse Mode")
    # Iterate through ALL crops to find the max yield for these weather conditions
    all_crops = data['Item'].unique()
    best_yield = 0
    best_crop_name = ""
    
    for c in all_crops:
        y = predict_yield(year, rain, pesticides, temp, area, c)
        if y > best_yield:
            best_yield = y
            best_crop_name = c
            
    is_optimal = (item == best_crop_name)

    # ---------------- 7. DISPLAY RESULTS ----------------
    
    # Row 1: KPIs
    st.divider()
    kpi1, kpi2, kpi3 = st.columns(3)
    
    with kpi1:
        st.markdown(f"""<div class="result-card">
            <h3 style="color:#555;">Predicted Yield</h3>
            <h1 style="color:{health_color}; font-size: 42px;">{current_yield}</h1>
            <p>tons/hectare</p>
        </div>""", unsafe_allow_html=True)
        
    with kpi2:
        st.markdown(f"""<div class="result-card">
            <h3 style="color:#555;">Crop Health</h3>
            <h1 style="color:{health_color}; font-size: 42px;">{health_status}</h1>
            <p>Based on historical trends</p>
        </div>""", unsafe_allow_html=True)
        
    with kpi3:
        rec_color = "#2e7d32" if is_optimal else "#d32f2f"
        rec_text = "✅ Great Choice!" if is_optimal else f"💡 Switch to {best_crop_name}"
        st.markdown(f"""<div class="result-card">
            <h3 style="color:#555;"> Recommendation</h3>
            <h2 style="color:{rec_color}; margin-top:10px;">{rec_text}</h2>
            <p>Potential: <b>{best_yield}</b> tons/ha</p>
        </div>""", unsafe_allow_html=True)

    # ---------------- 8. WHAT-IF ANALYSIS ----------------
    st.subheader("📊 Comparative Scenario Analysis")
    
    # Calculate Scenarios
    rain_plus_20 = predict_yield(year, rain * 1.2, pesticides, temp, area, item)
    temp_plus_2 = predict_yield(year, rain, pesticides, temp + 2, area, item)
    pest_minus_20 = predict_yield(year, rain, pesticides * 0.8, temp, area, item)
    
    scen_col1, scen_col2 = st.columns([2, 1])
    
    with scen_col1:
        # Bar Chart Comparison
        chart_data = pd.DataFrame({
            "Scenario": ["Current", "+20% Rain", "+2°C Temp", "-20% Pesticides"],
            "Yield (tons/ha)": [current_yield, rain_plus_20, temp_plus_2, pest_minus_20]
        })
        st.bar_chart(chart_data, x="Scenario", y="Yield (tons/ha)", color="#4caf50")
        
    with scen_col2:
        st.markdown("### Sensitivity Insights")
        st.metric("If Rain increases 20%", f"{rain_plus_20} tons", delta=f"{round(rain_plus_20 - current_yield, 2)}")
        st.metric("If Temp rises 2°C", f"{temp_plus_2} tons", delta=f"{round(temp_plus_2 - current_yield, 2)}")

    # ---------------- 9. PDF REPORTING ----------------
    st.divider()
    
    # Prepare inputs for PDF
    report_inputs = {
        "Year": year, "Rainfall": f"{rain} mm", "Pesticides": f"{pesticides} tons",
        "Temperature": f"{temp} °C", "Area": area, "Crop": item
    }
    
    pdf_bytes = generate_pdf(report_inputs, current_yield, best_crop_name, health_status)
    
    st.download_button(
        label="📄 Download Professional PDF Report",
        data=pdf_bytes,
        file_name=f"crop_report_{item}_{year}.pdf",
        mime="application/pdf",
    )

    # Update History for Session
    st.session_state.history.append({"Crop": item, "Yield": current_yield, "Scenario": "User Input"})
    # ---------------- 10. AGRI-BOT (CONTEXT AWARE AI) ----------------
# ---------------- 10. AGRI-BOT (SMART CONTEXT AWARE AI) ----------------
st.divider()
st.markdown(f"""
<div style="background-color: #e8f5e9; padding: 20px; border-radius: 15px; border: 1px solid #c8e6c9;">
    <h3 style="color: #2e7d32; margin:0;">🤖 Ask Agri-Bot</h3>
    <p style="color: #555; margin:0;">I have specific data for <b>{item}</b>. Ask me about <b>Water</b>, <b>Fertilizer</b>, <b>Pests</b>, or <b>Soil</b>.</p>
</div>
""", unsafe_allow_html=True)

# A. THE BRAIN: Knowledge Base for your 9 Specific Crops
CROP_DB = {
    "Maize": {
        "water": "💧 **Moderate Need (500-800 mm):** \nMaize is sensitive to both drought and waterlogging! \n- **Critical Stages:** Flowering (Silking) and Grain filling. \n- **Advice:** Irrigate every 10-12 days in dry spells.",
        "ferti": "🧪 **Heavy Feeder:** NPK Ratio **120:60:40 kg/ha**. \n- **Basal:** Apply full Phosphorus & Potash. \n- **Top Dressing:** Apply Urea (Nitrogen) at knee-high stage. \n- **Tip:** Add Zinc Sulphate if leaves show white stripes.",
        "pest": "⚠️ **Major Threat:** Fall Armyworm. \n- **Remedy:** Spray Emamectin Benzoate (0.4g/L) or use pheromone traps.",
        "soil": "🟤 Deep, fertile, well-drained loamy soil. Avoid saline or waterlogged areas."
    },
    "Plantains and others": {
        "water": "💧 **High Need (1500-2000 mm):** \nPlantains love moisture! \n- **Advice:** Requires frequent watering (every 3-4 days in summer). Mulching is essential to keep roots cool and moist.",
        "ferti": "🧪 **Potash Lover:** High K requirement. \n- **Ratio:** 200g N : 50g P : **250g K** per plant per year. \n- **Tip:** Apply fertilizer in small split doses every month.",
        "pest": "⚠️ **Threats:** Banana Weevil and Sigatoka Leaf Spot. \n- **Remedy:** Keep the base of the plant clean and remove dry leaves.",
        "soil": "🟤 Rich, well-drained loamy soil with high organic matter (Compost)."
    },
    "Potatoes": {
        "water": "💧 **Moderate Need (500-700 mm):** \nRequires consistent moisture for tuber formation. \n- **Advice:** Stop watering 10 days before harvest to let the skin harden.",
        "ferti": "🧪 **High Nutrition:** NPK Ratio **120:60:100 kg/ha**. \n- **Advice:** Potatoes need high Potash (K) for large tubers. Avoid Chloride-based fertilizers (use Sulphate of Potash).",
        "pest": "⚠️ **Threat:** Late Blight (black spots on leaves). \n- **Remedy:** Prophylactic spray of Mancozeb.",
        "soil": "🟤 Loose, friable sandy-loam soil. Soil must be loose for tubers to expand."
    },
    "Rice, paddy": {
        "water": "💧 **Very High Need (1200-1500 mm):** \n- **Vegetative Stage:** Maintain 2-5 cm standing water. \n- **Reproductive Stage:** Keep soil saturated. \n- **Harvest:** Drain field 10 days before cutting.",
        "ferti": "🧪 **Nitrogen Heavy:** NPK Ratio **100:50:50 kg/ha**. \n- **Advice:** Apply Nitrogen (Urea) in 3 splits to prevent leaching. \n- **Zinc:** Apply Zinc Sulphate if leaves turn rusty brown.",
        "pest": "⚠️ **Threats:** Stem Borer & Leaf Folder. \n- **Remedy:** Use Cartap Hydrochloride or light traps.",
        "soil": "🟤 Clay or Clay-Loam soils that hold water well. pH 5.5-6.5."
    },
    "Sorghum": {
        "water": "💧 **Low Need (300-450 mm):** \nVery drought-resistant crop (Camel of crops). \n- **Advice:** Only needs irrigation if rain fails during the flowering stage.",
        "ferti": "🧪 **Moderate Feeder:** NPK Ratio **80:40:40 kg/ha**. \n- **Tip:** Apply all Phosphorus and Potash at sowing.",
        "pest": "⚠️ **Threat:** Shoot Fly (attacks seedlings). \n- **Remedy:** Early sowing helps escape the attack. Use high seed rate.",
        "soil": "🟤 Can grow in poor soils, but prefers medium deep black soils."
    },
    "Soybeans": {
        "water": "💧 **Moderate Need (450-700 mm):** \n- **Critical:** Pod formation stage. Water stress here reduces yield drastically. \n- **Warning:** Highly sensitive to waterlogging. Ensure good drainage.",
        "ferti": "🧪 **Low Nitrogen:** NPK Ratio **20:60:40 kg/ha**. \n- **Fact:** As a legume, it fixes its own Nitrogen. Focus on Phosphorus (DAP) and Sulphur.",
        "pest": "⚠️ **Threat:** Girdle Beetle and Tobacco Caterpillar. \n- **Remedy:** Install bird perches.",
        "soil": "🟤 Well-drained loamy soil. pH 6.0-7.5."
    },
    "Sweet potatoes": {
        "water": "💧 **Low to Moderate (400-600 mm):** \n- **Advice:** Requires moist soil but cannot tolerate wet feet (soggy soil). Irrigate lightly.",
        "ferti": "🧪 **Potash Loving:** NPK Ratio **40:60:80 kg/ha**. \n- **Tip:** Too much Nitrogen causes lots of leaves but tiny tubers. Focus on Potash.",
        "pest": "⚠️ **Threat:** Sweet Potato Weevil. \n- **Remedy:** Earthing up (piling soil around base) helps prevent weevils reaching tubers.",
        "soil": "🟤 Sandy loam is best. Heavy clay soil results in misshapen tubers."
    },
    "Wheat": {
        "water": "💧 **Moderate Need (450-650 mm):** \nRequires 4-6 irrigations. \n- **Most Critical:** CRI Stage (21 days after sowing). If you miss this, yield drops by 25%.",
        "ferti": "🧪 **Balanced Diet:** NPK Ratio **120:60:40 kg/ha**. \n- **Advice:** Apply Nitrogen in 2 splits (Sowing + First Irrigation).",
        "pest": "⚠️ **Threat:** Rusts (Yellow/Brown spots) and Termites. \n- **Remedy:** Seed treatment is crucial for termites.",
        "soil": "🟤 Well-drained Loam or Clay Loam texture."
    },
    "Yams": {
        "water": "💧 **High Need (1000-1500 mm):** \nRequires a long rainy season (7-8 months). \n- **Advice:** Mulching is critical to conserve moisture.",
        "ferti": "🧪 **High Nutrition:** NPK Ratio **80:60:80 kg/ha**. \n- **Tip:** Responds very well to organic compost and poultry manure.",
        "pest": "⚠️ **Threat:** Yam Beetles. \n- **Remedy:** Crop rotation is the best defense.",
        "soil": "🟤 Deep, loose, fertile soil is required for the large tubers to penetrate easily."
    },
    "default": {
        "water": "💧 Maintain standard soil moisture. 1 inch per week.",
        "ferti": "🧪 Use a balanced NPK fertilizer. Adding organic compost is always beneficial.",
        "pest": "⚠️ Watch out for common pests. Neem oil is a safe organic repellent.",
        "soil": "🟤 Well-drained soil rich in organic matter is best."
    }
}

# B. THE LOGIC: Smart Intent Detection
def get_agri_response(user_query, crop_name):
    """
    Matches user intent (Water vs Fertilizer) to the Knowledge Base.
    """
    # 1. Normalize the input
    q = user_query.lower()
    
    # 2. Find the best match for the crop name in our DB
    db_key = "default"
    for key in CROP_DB.keys():
        if key.lower() in crop_name.lower():
            db_key = key
            break
            
    data = CROP_DB[db_key]
    
    # 3. Check User Intent (What are they asking?)
    
    # --- FERTILIZER ---
    if any(x in q for x in ["ferti", "urea", "dap", "npk", "nutrient", "food", "grow", "chem"]):
        return f"**🧪 Fertilizer Guide for {crop_name}:**\n\n{data['ferti']}"
        
    # --- WATER / IRRIGATION ---
    elif any(x in q for x in ["water", "rain", "irrig", "wet", "dry", "moist", "mm", "liter"]):
        return f"**💧 Water Requirements for {crop_name}:**\n\n{data['water']}"
        
    # --- PESTS / DISEASE ---
    elif any(x in q for x in ["pest", "bug", "worm", "insect", "virus", "disease", "spray"]):
        return f"**⚠️ Pest Control for {crop_name}:**\n\n{data['pest']}"
        
    # --- SOIL ---
    elif any(x in q for x in ["soil", "land", "dirt", "ground", "ph", "mud"]):
        return f"**🟤 Optimal Soil for {crop_name}:**\n\n{data['soil']}"
        
    # --- GENERAL GREETING / FALLBACK ---
    else:
        return f"🤖 I am the **{crop_name}** expert.\n\nTry asking me:\n- *'How much water?'*\n- *'Which fertilizer?'*\n- *'Common pests?'*"


# C. THE INTERFACE: Chat Loop
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input(f"Ask about {item}..."):
    # 1. Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 2. Get Smart Response
    bot_reply = get_agri_response(prompt, item)
    
    # 3. Show Bot Message
    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
    with st.chat_message("assistant"):
        st.markdown(bot_reply)
    
    # 4. Rerun to ensure UI stays stable
    st.rerun()
