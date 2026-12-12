[README.md](https://github.com/user-attachments/files/36253412/README.md)

# SolarClean Uzbekistan — MVP

## Ishga tushirish
1. Python 3.10+ o‘rnating.
2. Virtual muhit yarating:
   `python -m venv .venv`
3. Faollashtiring:
   Windows: `.venv\\Scripts\\activate`
   macOS/Linux: `source .venv/bin/activate`
4. Kutubxonalarni o‘rnating:
   `pip install -r requirements.txt`
5. Ilovani ishga tushiring:
   `streamlit run app.py`

## MVP tarkibi
- Streamlit dashboard
- Hudud/koordinata kiritish
- Open-Meteo 7 kunlik prognoz integratsiyasi
- Soddalashtirilgan soiling accumulation/removal modeli
- PV clean-reference energiya bahosi
- Tozalash iqtisodiyoti
- CSV eksport

## Muhim ilmiy cheklov
Hozirgi soiling modeli chang sensorining o‘lchovi yoki validatsiyalangan O‘zbekiston modeli emas. Kunlik changlanish koeffitsiyenti foydalanuvchi kiritadigan ssenariy parametridir. Shamol va yomg‘ir ta’siri soddalashtirilgan. Haqiqiy ishlatishdan oldin:
- soiling station yoki paired reference/soiled module tajribasi;
- irradiance va module-temperature sensorlari;
- inverter AC/DC ma’lumotlari;
- tozalashdan oldingi/keyingi o‘lchovlar
bilan model kalibrlanishi kerak.

## Keyingi ishlab chiqish
1. PostgreSQL va foydalanuvchi autentifikatsiyasi
2. NASA POWER va sifat nazoratidan o‘tgan meteorologik manbalar
3. PVWatts/PVlib asosidagi batafsil PV performance modeli
4. Satellite aerosol/dust data adapterlari
5. Modbus TCP va inverter CSV parserlari
6. Model uncertainty va confidence interval
7. Tajriba ma’lumotlari bilan model validatsiyasi
