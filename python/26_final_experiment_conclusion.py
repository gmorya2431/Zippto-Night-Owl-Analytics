
import pandas as pd

print("\n========== FINAL EXPERIMENT CONCLUSION ==========\n")

print("1. RANDOMIZATION AND PRE-EXPERIMENT BALANCE")
print("--------------------------------------------")
print("Free delivery users: 21,098")
print("Control users: 20,902")
print("Pre-experiment average orders:")
print("Free delivery: 1.6947")
print("Control: 1.7150")
print("Pre-experiment p-value: 0.2429")
print("Conclusion: No significant historical order difference.")

print("\n2. NIGHT ORDER FREQUENCY")
print("--------------------------------------------")
print("Free delivery: 0.7467 orders per assigned user")
print("Control: 0.6501 orders per assigned user")
print("Relative lift: +14.85%")
print("95% CI: +0.0670 to +0.1262 orders per user")
print("P-value: < 0.001")
print("Conclusion: Statistically significant increase.")

print("\n3. NIGHT CONVERSION")
print("--------------------------------------------")
print("Free delivery: 21.53%")
print("Control: 21.18%")
print("Difference: +0.35 percentage points")
print("95% CI: -0.43 to +1.14 percentage points")
print("P-value: 0.3773")
print("Conclusion: Conversion improvement is not significant.")

print("\n4. CONTRIBUTION MARGIN")
print("--------------------------------------------")
print("Free delivery contribution per assigned user: -Rs. 24.58")
print("Control contribution per assigned user: -Rs. 5.41")
print("Difference: -Rs. 19.17")
print("95% CI: -Rs. 20.50 to -Rs. 17.84")
print("P-value: 4.88e-174")
print("Conclusion: Free delivery significantly reduced contribution.")

print("\n5. WEEKLY LIFT")
print("--------------------------------------------")
weekly_lift = {
    "2026-09-28": 36.5735,
    "2026-10-05": 27.1882,
    "2026-10-12": 12.0466,
    "2026-10-19": 14.4234,
    "2026-10-26": 10.1906,
    "2026-11-02": 12.5093,
    "2026-11-09": 7.4668,
    "2026-11-16": -0.0289
}

for week, lift in weekly_lift.items():
    print(f"{week}: {lift:+.2f}%")

print("\n6. FINAL BUSINESS RECOMMENDATION")
print("--------------------------------------------")
print("Free delivery increased night order frequency,")
print("but did not significantly improve conversion.")
print("It also reduced contribution margin per assigned user.")
print("Recommendation: Do not roll out free delivery universally.")
print("Test targeted offers and improve night-time unit economics.")

print("\n========== EXPERIMENT ANALYSIS COMPLETED ==========")
