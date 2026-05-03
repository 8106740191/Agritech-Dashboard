#Crop Yield & Health Prediction

📌 Project Overview

This project predicts crop yield (tons/hectare) and analyzes crop health status based on user input such as rainfall, temperature, pesticides usage, area, and crop type.

It uses Machine Learning (Decision Tree Regression) to make predictions and provides visual insights using graphs.

---

🎯 Objectives

- Predict crop yield based on weather and agricultural factors
- Analyze crop health (Healthy / Moderate / Poor)
- Provide a user-friendly interface using Streamlit
- Visualize results using graphs

---

⚙️ Technologies Used

💻 Programming Language

- Python

🧠 Machine Learning

- Scikit-learn (Decision Tree Regression)

📊 Data Processing

- Pandas
- NumPy

📈 Visualization

- Matplotlib

🌐 Frontend / UI

- Streamlit

---

🏗️ System Architecture

User Input → Data Preprocessing → Machine Learning Model → Prediction → Output (Yield + Health + Graphs)

---

📂 Project Structure

project/
│
├── streamlit_app.py       # Main application
├── dtr.pkl                # Trained ML model
├── preprocessor.pkl       # Data preprocessing model
├── yield_df.csv           # Dataset
├── README.md              # Project documentation

---

▶️ How to Run the Project

1️⃣ Install Dependencies

pip install streamlit pandas numpy scikit-learn matplotlib

2️⃣ Run the Application

streamlit run streamlit_app.py

3️⃣ Open in Browser

http://localhost:8501

---

📊 Features

✔️ Crop Yield Prediction
✔️ Crop Health Classification
✔️ User Input Based Graphs
✔️ Interactive UI
✔️ Real-time Prediction

---

📈 How It Works

1. User enters:
   
   - Year
   - Rainfall
   - Temperature
   - Pesticides
   - Area
   - Crop

2. Data is processed using a preprocessor

3. Model predicts crop yield

4. Based on yield:
   
   - «3 → Healthy 🌱»
   - 2–3 → Moderate ⚠️
   - < 2 → Poor ❌

5. Output and graphs are displayed

---

📊 Example Output

- Predicted Yield: 4.95 tons/hectare
- Crop Health: Healthy 🌱

---

🚀 Future Enhancements

- Integration with live weather API 🌦️
- Mobile application 📱
- More advanced models (Random Forest, XGBoost)
- Real-time farmer recommendations

---

