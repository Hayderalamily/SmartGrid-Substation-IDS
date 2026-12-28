import numpy as np
import pandas as pd

# تثبيت البذرة العشوائية لضمان إمكانية إعادة إنتاج النتائج العلمية (Reproducibility)
np.random.seed(42)

def generate_normal_goose_traffic(num_samples=4000):
    """
    توليد حركة بيانات طبيعية لبروتوكول IEC 61850 GOOSE
    في الحالة المستقرة: stNum ثابت، sqNum يتزايد بانتظام، والفاصل الزمني مستقر حول 1000 ms.
    """
    data = []
    current_time_ms = 0.0
    st_num = 1
    sq_num = 0
    
    for _ in range(num_samples):
        # محاكاة حدوث حدث طبيعي نادر جداً (تغير حالة شرعي كل ~1500 رسالة)
        if np.random.rand() < 0.0005:
            st_num += 1
            sq_num = 0
            inter_arrival = np.random.uniform(2.0, 4.0)  # إعادة إرسال سريعة عند التغير الشرعي
            trip_status = 1
        else:
            sq_num += 1
            # تذبذب طفيف جداً في الشبكة (Jitter) حول 1000 ملي ثانية
            inter_arrival = np.random.normal(loc=1000.0, scale=5.0)
            trip_status = 0
            
        current_time_ms += inter_arrival
        packet_size = int(np.random.normal(loc=128, scale=2))  # حجم حزمة GOOSE القياسي بالبايت
        
        data.append({
            "timestamp_ms": round(current_time_ms, 3),
            "inter_arrival_ms": round(inter_arrival, 3),
            "packet_size_bytes": packet_size,
            "stNum": st_num,
            "sqNum": sq_num,
            "trip_status": trip_status,
            "attack_type": "Normal",
            "label": 0
        })
        
    return pd.DataFrame(data), current_time_ms, st_num

def generate_ddos_attack(start_time_ms, current_st_num, num_samples=600):
    """
    محاكاة هجوم حجب الخدمة (GOOSE DoS / Flooding):
    إغراق الشبكة بحزم متتالية بفواصل زمنية شبه معدومة لتعطيل معالجة أجهزة الحماية.
    """
    data = []
    current_time_ms = start_time_ms
    
    for i in range(num_samples):
        inter_arrival = np.random.uniform(0.2, 2.5)  # تدفق سريع جداً (أقل من 2.5 ملي ثانية)
        current_time_ms += inter_arrival
        packet_size = int(np.random.uniform(120, 512))  # أحجام حزم متذبذبة أو متضخمة
        
        data.append({
            "timestamp_ms": round(current_time_ms, 3),
            "inter_arrival_ms": round(inter_arrival, 3),
            "packet_size_bytes": packet_size,
            "stNum": current_st_num,
            "sqNum": i + 1,  # تسلسل وهمي متسارع
            "trip_status": 0,
            "attack_type": "DDoS_Flooding",
            "label": 1
        })
        
    return pd.DataFrame(data), current_time_ms

def generate_fdi_attack(start_time_ms, current_st_num, num_samples=400):
    """
    محاكاة هجوم حقن البيانات المزيفة (False Data Injection / Spoofed Trip):
    محاولة إرسال أمر فصل وهمي (Trip = 1) بقفزة غير شرعية في stNum وتوقيت شاذ.
    """
    data = []
    current_time_ms = start_time_ms
    
    for _ in range(num_samples):
        # المهاجم يحقن الحزمة بين الرسائل الدورية
        inter_arrival = np.random.uniform(15.0, 80.0)
        current_time_ms += inter_arrival
        
        # قفزة مفاجئة وغير منطقية في stNum لإجبار جهاز الحماية على قبول الرسالة
        spoofed_st_num = current_st_num + np.random.randint(5, 50)
        packet_size = int(np.random.normal(loc=142, scale=4))  # اختلاف طفيف بسبب تعديل الحمولة
        
        data.append({
            "timestamp_ms": round(current_time_ms, 3),
            "inter_arrival_ms": round(inter_arrival, 3),
            "packet_size_bytes": packet_size,
            "stNum": spoofed_st_num,
            "sqNum": 0,
            "trip_status": 1,  # أمر فصل مزيف (Malicious Trip Command)
            "attack_type": "False_Data_Injection",
            "label": 2
        })
        
    return pd.DataFrame(data)

if __name__ == "__main__":
    print("Generating IEC 61850 GOOSE Substation Traffic Dataset...")
    
    # 1. توليد البيانات الطبيعية
    df_normal, last_time, last_st = generate_normal_goose_traffic(num_samples=4000)
    
    # 2. توليد هجوم DDoS
    df_ddos, last_time_after_ddos = generate_ddos_attack(last_time, last_st, num_samples=600)
    
    # 3. توليد هجوم حقن البيانات المزيفة (FDI)
    df_fdi = generate_fdi_attack(last_time_after_ddos, last_st, num_samples=400)
    
    # دمج البيانات وخلطها عشوائياً لتكون جاهزة لتدريب نماذج تعلم الآلة
    full_dataset = pd.concat([df_normal, df_ddos, df_fdi], ignore_index=True)
    full_dataset = full_dataset.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # حفظ الملف
    output_file = "smart_grid_goose_dataset.csv"
    full_dataset.to_csv(output_file, index=False)
    
    print(f"Dataset successfully saved to '{output_file}'!")
    print(f"Total records: {len(full_dataset)}")
    print("\nClass Distribution:")
    print(full_dataset["attack_type"].value_counts())