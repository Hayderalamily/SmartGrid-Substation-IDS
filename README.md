# SmartGrid-Substation-IDS: Lightweight ML-Based Intrusion Detection for IEC 61850 GOOSE Communications

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-RandomForest-orange)
![Domain](https://img.shields.io/badge/Domain-Smart%20Grid%20Cybersecurity-green)

## 1. Overview & Motivation
Modern electrical power substations rely on the **IEC 61850 GOOSE (Generic Object Oriented Substation Event)** protocol to transmit time-critical protective relaying signals (such as trip commands) directly over Ethernet Layer 2. To meet strict sub-4 ms latency requirements (IEC 61850-5), GOOSE messages typically lack built-in cryptographic authentication, leaving critical substation infrastructure vulnerable to **DDoS Flooding** and **False Data Injection (FDI / Spoofed Trip)** attacks.

This repository presents a lightweight, Python-based **Intrusion Detection System (IDS)** proof-of-concept that models realistic GOOSE traffic behavior (`stNum`, `sqNum`, inter-arrival timing) and leverages a **Random Forest** classifier to detect cyber-attacks with high accuracy and microsecond-level inference latency.

---

## 2. Project Structure
```text
SmartGrid-Substation-IDS/
├── generate_traffic.py          # Synthetic IEC 61850 GOOSE traffic & cyber-attack generator
├── ids_model.py                 # Lightweight Random Forest IDS training, evaluation & latency benchmark
├── smart_grid_goose_dataset.csv # Generated dataset (5,000 labeled GOOSE frames)
├── ids_evaluation_results.png   # Confusion matrix & feature importance visualization
└── README.md                    # Project documentation
```

---

## 3. Methodology

### A. Traffic & Attack Modeling (`generate_traffic.py`)
The simulator models three distinct operational states across **5,000 GOOSE frames**:
* **Normal Traffic (Label `0` — 4,000 frames):** Steady-state periodic heartbeats (~1000 ms interval with realistic network jitter, constant `stNum`, incrementing `sqNum`) alongside rare legitimate state transitions (rapid 2–4 ms retransmission burst).
* **DDoS Flooding (Label `1` — 600 frames):** High-frequency packet bursts (0.2–2.5 ms inter-arrival time) with inflated payload sizes designed to exhaust IED/multiplexer buffers.
* **False Data Injection / Spoofed Trip (Label `2` — 400 frames):** Malicious injection of `trip_status = 1` accompanied by an abnormal jump in `stNum` (+5 to +50) and anomalous inter-arrival timing.

### B. Lightweight ML Classification & Latency Benchmarking (`ids_model.py`)
* **Model:** `RandomForestClassifier` (`n_estimators=50`, `max_depth=10`) chosen to balance detection accuracy with deterministic, low-overhead execution.
* **Features Extracted:** `inter_arrival_ms`, `packet_size_bytes`, `stNum`, `sqNum`, `trip_status`.
* **Compliance Check:** Evaluates average per-packet inference latency in microseconds (`µs`) against the strict **IEC 61850-5** protection limit (`< 3000 µs`).

---

## 4. Evaluation Results
The model achieves near-100% classification accuracy across all three traffic classes while maintaining an average inference latency of only a few microseconds per packet—well within real-time teleprotection constraints.

![IDS Evaluation Results](ids_evaluation_results.png)

---

## 5. How to Run

1. **Install dependencies:**
   ```bash
   pip install numpy pandas scikit-learn matplotlib seaborn
   ```
2. **Generate the synthetic GOOSE dataset:**
   ```bash
   python3 generate_traffic.py
   ```
3. **Train the IDS model and generate evaluation plots:**
   ```bash
   python3 ids_model.py
   ```

---

## 6. Author
**Hayder Noori Al-Amily**  
Telecommunications Engineer (MSc, UPB.ro) | Substation Communications & Smart Grid Security  
*Feel free to reach out for research collaborations in Smart Grid Cybersecurity and Critical Infrastructure Protection.*