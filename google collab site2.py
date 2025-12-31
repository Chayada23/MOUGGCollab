#mount gg collab with drive
from google.colab import drive
drive.mount('/content/drive')

#
import pandas as pd
import numpy as np
from google.colab import files
from scipy.stats import linregress

# -----------------------------
# 1️⃣ อัปโหลดไฟล์ heart_rate
# -----------------------------
print("Upload heart_rate files")

#file.upload() mix file for upload  
uploaded_hr = files.upload()

hr_data = {}
for filename in uploaded_hr.keys():
    df = pd.read_csv(filename)
    df['datetime'] = pd.to_datetime(df['epoch'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['datetime','pulse_rate'])
    df = df[df['datetime'].dt.hour < 12]  # ก่อนเที่ยง
    person = filename.replace('.csv','')
    hr_data[person] = df
# -----------------------------
# 2️⃣ อัปโหลดไฟล์ Leq
# -----------------------------
print("Upload Leq files")
uploaded_leq = files.upload()

laeq_data = {}
for filename in uploaded_leq.keys():
    df = pd.read_csv(filename)
    df['datetime'] = pd.to_datetime(df['Start Time'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['datetime','Leq'])
    df = df[df['datetime'].dt.hour < 12]  # ก่อนเที่ยง

    # คำนวณ LAeq
    Leq_values = df['Leq'].dropna().values
    if len(Leq_values) > 0:
        LAeq = 10 * np.log10(np.mean(10**(Leq_values/10)))
    else:
        LAeq = np.nan

    person = filename.replace('.csv','')
    laeq_data[person] = LAeq

# -----------------------------
# 3️⃣ สร้าง mean_per_person สำหรับ regression
# -----------------------------
mean_list = []
for person in hr_data.keys():
    if person in laeq_data:
        mean_hr = hr_data[person]['pulse_rate'].mean()
        LAeq_person = laeq_data[person]
        mean_list.append({'PersonID': person, 'Mean_HR': mean_hr, 'LAeq': LAeq_person})

mean_per_person = pd.DataFrame(mean_list)
print("Mean per person:")
print(mean_per_person)

# -----------------------------
# 4️⃣ Linear Regression
# -----------------------------
if len(mean_per_person) >= 2:
    x = mean_per_person['LAeq'].values
    y = mean_per_person['Mean_HR'].values

    slope, intercept, r_value, p_value, std_err = linregress(x, y)

    print("\nLinear Regression Result:")
    print(f"Slope: {slope}")
    print(f"Intercept: {intercept}")
    print(f"R²: {r_value**2}")
    print(f"P-value: {p_value}")
else:
    print("ไม่มีข้อมูลเพียงพอสำหรับทำ regression (ต้องมีอย่างน้อย 2 คน)")

X = summary[['Leq']]      # ต้องเป็น 2D
y = summary['Mean_HR']

from sklearn.linear_model import LinearRegression

model = LinearRegression()
model.fit(X, y)

r2 = model.score(X, y)

print("R² =", r2)

#
y_pred = model.predict(X)

plt.figure()
plt.scatter(summary['Leq'], summary['Mean_HR'], label='Data')
plt.plot(summary['Leq'], y_pred, label='Linear Regression')

plt.xlabel('LAeq (dB)')
plt.ylabel('Mean HR')
plt.title(f'Mean HR vs Leq (Point2), R² = {r2:.6f}')
plt.legend()
plt.show()


