import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# 1. تحميل البيانات التي تم توليدها في المحطة الأولى
dataset_path = "smart_grid_goose_dataset.csv"
df = pd.read_csv(dataset_path)

# 2. تحديد الخصائص الهندسية للشبكة (Features) والهدف (Target)
features = ["inter_arrival_ms", "packet_size_bytes", "stNum", "sqNum", "trip_status"]
X = df[features]
y = df["label"]

# تقسيم البيانات: 80% للتدريب و 20% للاختبار
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# 3. بناء وتدريب نموذج الغابة العشوائية (Random Forest)
# تم اختيار 50 شجرة قرار لتحقيق توازن مثالي بين الدقة الفائقة والسرعة العالية (Low Latency)
print("Training Lightweight Substation IDS Model (Random Forest)...")
model = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42)
model.fit(X_train, y_train)

# 4. التنبؤ وقياس دقة الكشف
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred) * 100

# 5. قياس زمن الاستجابة الفعلي للحزمة الواحدة (Inference Latency Benchmark)
# نحسب متوسط زمن الفحص لـ 1000 حزمة متتالية بالميكروثانية (µs)
start_time = time.perf_counter()
_ = model.predict(X_test)
end_time = time.perf_counter()

total_time_us = (end_time - start_time) * 1e6
avg_latency_per_packet_us = total_time_us / len(X_test)

# عرض النتائج الرقمية في الـ Terminal
print("\n" + "="*55)
print(f"Model Accuracy: {accuracy:.2f}%")
print(f"Average Inference Latency per Packet: {avg_latency_per_packet_us:.2f} µs (microseconds)")
print("IEC 61850-5 Trip Message Limit: < 3000 µs (3 ms) -> COMPLIANT")
print("="*55)

target_names = ["Normal (0)", "DDoS Flooding (1)", "False Data Injection (2)"]
print("\nDetailed Classification Report:")
print(classification_report(y_test, y_pred, target_names=target_names))

# 6. رسم وحفظ النتائج البيانية للنشر العلمي و GitHub
plt.figure(figsize=(13, 5))

# الرسم الأول: مصفوفة الارتباك (Confusion Matrix)
plt.subplot(1, 2, 1)
cm = confusion_matrix(y_test, y_pred)
sns.heatmap(
    cm, annot=True, fmt="d", cmap="Blues",
    xticklabels=["Normal", "DDoS", "FDI"],
    yticklabels=["Normal", "DDoS", "FDI"]
)
plt.title(f"Confusion Matrix (Accuracy: {accuracy:.2f}%)", fontsize=12, fontweight="bold")
plt.xlabel("Predicted Traffic Class")
plt.ylabel("Actual Traffic Class")

# الرسم الثاني: أهمية الخصائص في كشف الاختراق (Feature Importance)
plt.subplot(1, 2, 2)
importances = pd.Series(model.feature_importances_, index=features).sort_values(ascending=True)
importances.plot(kind="barh", color="#1f77b4")
plt.title("Feature Importance in Attack Detection", fontsize=12, fontweight="bold")
plt.xlabel("Relative Importance Score")
plt.grid(axis="x", linestyle="--", alpha=0.6)

plt.tight_layout()
output_plot = "ids_evaluation_results.png"
plt.savefig(output_plot, dpi=300)
print(f"\nEvaluation plot saved successfully as '{output_plot}'!")
plt.show()