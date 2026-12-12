
import streamlit as st
import pandas as pd
import numpy as np

from soiling import simulate_soiling
from pv_model import estimate_clean_energy
from economics import cleaning_decision
from weather import get_weather
from weather import (
    search_uzbekistan_postcode,
    search_uzbekistan_place,
    get_weather
)

st.set_page_config(page_title="SolarClean Uzbekistan", page_icon="☀️", layout="wide")
st.title("☀️ SolarClean Uzbekistan")
st.caption("Quyosh panellarining changlanishini baholash va tozalash vaqtini iqtisodiy optimallashtirish")

with st.sidebar:
    st.header("PV tizim sozlamalari")
    region = st.selectbox("Hudud", ["Jizzax", "Toshkent", "Samarqand", "Buxoro", "Navoiy",
                                     "Qashqadaryo", "Surxondaryo", "Farg‘ona", "Andijon",
                                     "Namangan", "Sirdaryo", "Xorazm", "Qoraqalpog‘iston"])
    lat = st.number_input("Kenglik (°)", value=40.12, min_value=30.0, max_value=46.0, step=0.01)
    lon = st.number_input("Uzunlik (°)", value=67.84, min_value=55.0, max_value=74.0, step=0.01)
    capacity = st.number_input("O‘rnatilgan quvvat (kWp)", min_value=0.1, value=100.0, step=1.0)
    tilt = st.slider("Panel qiyaligi (°)", 0, 60, 25)
    azimuth = st.slider("Azimut (°; janub = 180)", 0, 360, 180)
    tariff = st.number_input("Elektr energiyasi qiymati (so‘m/kWh)", min_value=0.0, value=1000.0, step=50.0)
    clean_cost = st.number_input("Bir martalik tozalash xarajati (so‘m)", min_value=0.0, value=250000.0, step=10000.0)
    water_l = st.number_input("Tozalash uchun suv (litr)", min_value=0.0, value=50.0, step=5.0)
    st.divider()
    st.subheader("Changlanish modeli")
    deposition = st.slider("Kunlik changlanish koeffitsiyenti (%/kun)", 0.0, 1.0, 0.18, 0.01)
    rain_eff = st.slider("Yomg‘ir tozalash samarasi", 0.0, 1.0, 0.35, 0.05)
    initial_loss = st.slider("Boshlang‘ich chang yo‘qotishi (%)", 0.0, 30.0, 0.0, 0.5)

st.info("MVP rejimi: ob-havo API mavjud bo‘lsa prognoz olinadi; API ishlamasa, foydalanuvchi kiritgan ssenariy qiymatlari ishlatiladi. Changlanish qiymatlari model bahosi, sensor o‘lchovi emas.")

c1, c2, c3 = st.columns(3)
with c1:
    days = st.slider("Simulyatsiya davri (kun)", 7, 90, 30)
with c2:
    daily_irr = st.number_input("Kunlik quyosh nurlanishi (kWh/m²/kun)", 1.0, 9.0, 5.0, 0.1)
with c3:
    module_temp = st.number_input("O‘rtacha modul harorati (°C)", -10.0, 85.0, 45.0, 1.0)

weather = None
if st.button("Ob-havo prognozini yuklash"):
    try:
        weather = get_forecast(lat, lon, days=min(days, 7))
        st.session_state["weather"] = weather
        st.success("Ob-havo prognozi olindi.")
    except Exception as e:
        st.warning(f"API ma’lumoti olinmadi: {e}. Ssenariy qiymatlaridan foydalaning.")

if "weather" in st.session_state:
    st.subheader("Ob-havo prognozi (Open-Meteo)")
    st.dataframe(st.session_state["weather"], use_container_width=True)

st.subheader("Model ssenariysi")
col_a, col_b = st.columns(2)
with col_a:
    avg_rain = st.number_input("Kunlik o‘rtacha yog‘in (mm/kun)", 0.0, 50.0, 0.2, 0.1)
with col_b:
    avg_wind = st.number_input("O‘rtacha shamol tezligi (m/s)", 0.0, 30.0, 2.0, 0.5)

rain = np.full(days, avg_rain)
wind = np.full(days, avg_wind)
history = simulate_soiling(days, deposition, rain, wind, rain_eff, initial_loss, tilt)
df = pd.DataFrame(history)

clean_energy = estimate_clean_energy(capacity, daily_irr, module_temp, azimuth)
df["clean_energy_kwh_day"] = clean_energy
df["soiled_energy_kwh_day"] = clean_energy * df["soiling_ratio"]
df["loss_kwh_day"] = df["clean_energy_kwh_day"] - df["soiled_energy_kwh_day"]

decision = cleaning_decision(
    soiling_loss_fraction=1 - float(df["soiling_ratio"].iloc[-1]),
    clean_energy_kwh_day=clean_energy,
    tariff_uzs=tariff,
    cleaning_cost_uzs=clean_cost,
    forecast_rain_mm=avg_rain * 3,
    forecast_rain_effectiveness=rain_eff,
)

st.subheader("Asosiy ko‘rsatkichlar")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Baholangan Soiling Ratio", f"{df['soiling_ratio'].iloc[-1]*100:.1f}%")
m2.metric("Chang sababli yo‘qotish", f"{(1-df['soiling_ratio'].iloc[-1])*100:.1f}%")
m3.metric("Kunlik toza tizim ishlab chiqarishi", f"{clean_energy:,.1f} kWh")
m4.metric("Kunlik energiya yo‘qotishi", f"{df['loss_kwh_day'].iloc[-1]:,.1f} kWh")

left, right = st.columns(2)
with left:
    st.markdown("**Changlanish dinamikasi**")
    st.line_chart(df.set_index("day")[["soiling_ratio"]])
with right:
    st.markdown("**Kutilayotgan va changlangan panel ishlab chiqarishi**")
    st.line_chart(df.set_index("day")[["clean_energy_kwh_day", "soiled_energy_kwh_day"]])

st.subheader("Tozalash bo‘yicha iqtisodiy tavsiya")
st.metric("Joriy kunlik moliyaviy yo‘qotish", f"{decision['daily_loss_value_uzs']:,.0f} so‘m")
st.metric("Tozalash xarajatining qoplanish muddati", decision["payback_days_label"])
if decision["status"] == "CLEAN_NOW":
    st.success(decision["message"])
elif decision["status"] == "WAIT_RAIN":
    st.info(decision["message"])
else:
    st.warning(decision["message"])

st.caption("Eslatma: bu MVP ilmiy validatsiyadan o‘tmagan dastlabki modeldir. Tijorat qarori uchun real irradiance, modul harorati, inverter ma’lumotlari va nazorat paneli o‘lchovlari bilan kalibrlash talab etiladi.")
st.download_button("Hisob-kitoblarni CSV yuklab olish", df.to_csv(index=False).encode("utf-8"), "solarclean_simulation.csv", "text/csv")
