**1. Worth building? Signal vs. noise**
Plainly: **this is over-engineered.** Raw wrist heart rate (HR) in the backcountry is mostly noise—exertion, terrain, pack weight, heat, dehydration, altitude, and wrist-PPG motion artifacts constantly spike HR. "Several people elevated in one area" usually means a group climbing the same grade in hot weather, not an emergency. Established practice agrees:
- **Lone-worker / man-down** devices use immobility, fall detection, and missed check-in timers—not HR—because HR false alarms cause alert fatigue and users turn them off.
- **Military and firefighter physiological monitoring** (e.g., USARIEM ECTemp) estimates **heat strain** from sequential HR using Kalman filtering, personal resting baselines, continuous time-series data, and ECG chest straps—not noisy wrist optics or raw group thresholds.

**2. Offline Android reality by watch**
- **Apple Watch:** Impossible from Android. No Android pairing, HealthKit is iOS-only, and it does not broadcast standard BLE HR.
- **Garmin:** Live offline HR requires manually enabling "Broadcast Heart Rate" over BLE—forcing BASTION to add Bluetooth permissions (breaking its Meshtastic link-isolation rule) and draining watch battery. Garmin Connect lacks reliable offline Health Connect sync.
- **Wear OS / Galaxy Watch:** Live HR requires a custom Wear OS companion app (Wearable Data Layer via Bluetooth/Play Services, or direct BLE permissions). **Health Connect** avoids Bluetooth permissions and works locally offline (e.g., Samsung Health), but updates are delayed (minutes to hours) and inconsistent across vendors.

**3. Simplest proven design for the goal**
Skip wearables; use **phone-only timed check-ins** (plus optional local immobility prompts):
- **Measured:** Explicit status (OK / Need Check) and a check-in timer—never biometrics.
- **Trigger:** Unanswered scheduled check-in or local immobility prompt after a 2-minute audible/vibrate countdown.
- **Mesh traffic:** One fixed notice (<30 bytes) sent only on missed check-in or manual tap—zero periodic telemetry on scarce LoRa airtime.
- **Consent & privacy:** Per-trip opt-in; no health data stored or broadcast; cleared by the wipe PIN.
- **False alarms:** Mandatory local cancel countdown before transmitting.

**4. What not to build**
Do not add Bluetooth permissions to BASTION, multi-brand watch SDKs or Wear OS companion apps, periodic HR broadcasts over LoRa, spatial HR clustering, or wrist-PPG heat-strain alerts.

DON'T BUILD
