"""Power section calculator. Edit the inputs, then run: python power_calc.py (needs numpy)."""
import numpy as np
pi = np.pi

# ---- Inputs you may want to change ----
FSW = 400e3            # switching frequency, Hz
L = 6.8e-6             # inductor, H (Coilcraft XAL7070-682)
DCR = 0.0196           # inductor resistance, ohm max
RTOP, RBOT = 53.6e3, 10.2e3        # feedback divider
RUV1, RUV2 = 442e3, 90.9e3         # EN divider
RC, CC, CP = 16.9e3, 4.7e-9, 47e-12  # compensation
CER, CER_ESR = 87.4e-6, 0.0017     # 3 x 47 uF after derating (TI example value)
BULK = 470e-6                      # servo rail bulk capacitor, F
VBAT = {"3S empty": 9.0, "3S full": 12.6, "4S full": 16.8, "6S full": 25.2}
SERVO_I, LOGIC_I = 5.0, 2.1        # peak design loads, A

# ---- TPS54560 datasheet typical values ----
VREF, RDS, TON, GMPS, GMEA = 0.8, 0.092, 135e-9, 17, 350e-6
IHYS, I1, VEN, THETA, ILIM_MIN, ILIM_MAX = 3.4e-6, 1.2e-6, 1.2, 42, 6.3, 8.8
RO_EA = 10000 / GMEA   # assumes ~80 dB error-amp gain
VF = 0.70              # B560C at 5 A

def ripple(vin, vo, l=L, f=FSW): return vo * (vin - vo) / (vin * l * f)

def loop(iout, bulk=0.0, besr=0.03):
    """Simplified current-mode loop. Returns crossover Hz, phase margin deg."""
    f = np.logspace(1, np.log10(FSW / 2), 40000); s = 2j * pi * f
    y = iout / VOUT + 1 / (CER_ESR + 1 / (s * CER))
    if bulk: y = y + 1 / (besr + 1 / (s * bulk))
    zc = 1 / (1 / RO_EA + 1 / (RC + 1 / (s * CC)) + s * CP)
    t = VREF / VOUT * GMEA * zc * GMPS / y * np.exp(-s / (2 * FSW))
    i = np.where(np.abs(t) < 1)[0][0]
    return f[i], 180 + np.degrees(np.unwrap(np.angle(t)))[i]

def losses(vin, i):
    """Estimated IC and diode heat, W. RDS(on) raised 50% for a hot part."""
    d = (VOUT + VF) / (vin + VF)
    ic = i*i*d*RDS*1.5 + vin*i*FSW*(vin*0.16e-9 + 3e-9) + vin*3e-9*FSW + vin*146e-6
    return ic, i * (1 - d) * VF

VOUT = VREF * (1 + RTOP / RBOT)

if __name__ == "__main__":
    print("== Check against TI's worked example (TI value in brackets) ==")
    print(f"RT {101756*400**-1.008:.0f} k [243 k]")
    print(f"L min {(60-5)/(5*.3)*5/(60*FSW)*1e6:.1f} uH [7.6]")
    print(f"I peak {5+ripple(60,5,7.2e-6)/2:.2f} A [5.8]")
    print(f"fsw max {(5*.011+5+.7)/(60-5*.092+.7)/TON/1e3:.0f} kHz [708]")
    r1 = 1.5/IHYS; print(f"UVLO R {r1/1e3:.0f} k, {VEN/((6.5-VEN)/442e3+I1)/1e3:.1f} k [442 k, 90.9 k]")
    fp = 5/(2*pi*5*CER); print(f"mod pole {fp:.0f} Hz [1821], Cc {1e12/(2*pi*16.9e3*fp):.0f} pF [5172]")
    print(f"Rc {2*pi*30e3*CER/GMPS*5/(VREF*GMEA)/1e3:.1f} k [16.8 k]")
    print("\n== This design ==")
    print(f"Output {VOUT:.2f} V, worst case {.792*(1+RTOP*.99/(RBOT*1.01)):.2f} to {.808*(1+RTOP*1.01/(RBOT*.99)):.2f} V")
    vstart = RUV1*(VEN/RUV2 - I1) + VEN
    print(f"Starts at {vstart:.2f} V, stops at {vstart-IHYS*RUV1:.2f} V")
    for n, v in VBAT.items():
        d = ripple(v, VOUT)
        ic5, di5 = losses(v, 5); ic2, di2 = losses(v, 2)
        pin = VOUT*(SERVO_I+LOGIC_I)/.85
        print(f"{n:9} {v:5.1f} V: ripple {d:.2f} A, peak {5+d/2:.2f} A, avg limit >= {ILIM_MIN-d/2:.2f} A, "
              f"on-time {VOUT/v/FSW*1e9:.0f} ns | 5 A: IC {ic5:.2f} W (+{ic5*THETA:.0f} C), diode {di5:.2f} W"
              f" | 2 A: IC {ic2:.2f} W (+{ic2*THETA:.0f} C), diode {di2:.2f} W | board input {pin/v:.1f} A")
    print("\nLoop (target: phase margin above 45 deg)")
    for name, b, e in [("logic, no bulk", 0, 0)] + [(f"servo, 470 uF {int(x*1e3)} mohm", BULK, x) for x in (.01, .02, .03, .05, .1, .3)]:
        print(f"  {name:24}", "  ".join("%.1fA: %.1f kHz/%.0f deg" % (i, loop(i,b,e)[0]/1e3, loop(i,b,e)[1]) for i in (.5, 2, 5)))
    print("\n3.3 V main LDO (rise at 60.3 and 92.5 C/W)")
    for i in (.35, .6):
        p = (VOUT - 3.3) * i; print(f"  {i} A: {p:.2f} W, +{p*60.3:.0f} to +{p*92.5:.0f} C")
    print("Mux switchover: " + ", ".join(f"{v*(1+33/10):.2f}" for v in (.92, 1, 1.08)) + " V")
    print("ADC pin: " + ", ".join(f"{n} {v/11:.2f} V" for n, v in VBAT.items()) + f"; full scale {3.3*11:.1f} V; 5 V rails {VOUT/2:.2f} V")
    for i in (1.5, 4.6): print(f"P-FET at {i} A: {i*i*.035*1.5:.2f} W")
