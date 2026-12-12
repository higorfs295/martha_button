"""Transitório da chave P-MOS (fase 2) — modelo nodal simples, integração explícita.
Nós: G (gate), X (nó do capacitor de soft-start), VOUT. VIN fixo (fonte do P-MOS).
Modelo do MOSFET: quadrático (saturação/linear), Vth=1,7 V, k ajustado p/ platô ~2-2,5 V em poucos A.
[PREMISSA] Cload=1500 uF, carga ao ligar = 2 A (standby dos 20 MX-28) quando VOUT>8 V; ao desligar = 10 A constantes.
Serve para comparar TOPOLOGIAS (ordem de grandeza), não para prever o valor exato na placa."""
import numpy as np, json

def fet_id(vsg, vsd, vth=1.7, k=14.0):
    if vsg <= vth or vsd <= 0: return 0.0
    ov = vsg - vth
    return 0.5*k*ov*ov if vsd >= ov else k*(ov*vsd - 0.5*vsd*vsd)

def simula(VIN, R1, R2, C1, C2=0.0, R3=1e3, R4=100e3, r4_para="VIN", diodo=True,
           ligar=True, CL=1500e-6, Iload_on=2.0, Iload_off=10.0, T=40e-3, dt=0.5e-6,
           Cgs_int=14.2e-9, Cgd_int=0.18e-9):
    Cg = C1 + Cgs_int
    usa_c2 = C2 > 0
    if usa_c2:
        M = np.array([[Cg+Cgd_int, 0, -Cgd_int], [0, C2, -C2], [-Cgd_int, -C2, CL+Cgd_int+C2]])
    else:
        M = np.array([[Cg+Cgd_int, 0, -Cgd_int], [0, 1e-12, 0], [-Cgd_int, 0, CL+Cgd_int]])
    Mi = np.linalg.inv(M)
    vdiv = VIN*R1/(R1+R2)            # Vsg final com Q3 ligado
    if ligar:
        G, V = VIN, 0.0
        X = VIN if r4_para == "VIN" else 0.0
        en = True
    else:
        G = VIN - vdiv; V = VIN - 0.05
        X = (G + 0.6) if (r4_para == "VIN" and diodo) else (0.0 if diodo else G)
        en = False
    n = int(T/dt); t_log = []; v_log = []; g_log = []; id_log = []
    E = 0.0; Imax = 0.0
    for i in range(n):
        vsg = VIN - G; vsd = VIN - V
        Id = fet_id(vsg, vsd)
        if ligar:
            Il = Iload_on if V > 8 else 0.0
        else:
            Il = Iload_off
        Ifw = max(0.0, (-V - 0.4)/0.01)          # roda-livre (D10) segura VOUT >= -0,4 V
        iR1 = (VIN - G)/R1
        iR2 = (G/R2) if en else 0.0
        if usa_c2:
            if diodo:
                iD = max(0.0, (X - G - 0.6)/R3)
            else:
                iD = (X - G)/R3                    # sem diodo: só o resistor em série
            iR4 = ((VIN - X) if r4_para == "VIN" else (0.0 - X))/R4 if diodo else 0.0
        else:
            iD = 0.0; iR4 = 0.0
        IG = iR1 - iR2 + iD
        IX = iR4 - iD
        IV = Id - Il + Ifw
        dG, dX, dV = Mi @ np.array([IG, IX, IV])
        G += dG*dt; X += dX*dt; V += dV*dt
        E += Id*max(vsd, 0)*dt
        Iin = Id
        Imax = max(Imax, Iin)
        if i % 40 == 0:
            t_log.append(i*dt); v_log.append(V); g_log.append(VIN-G); id_log.append(Id)
    t = np.array(t_log); v = np.array(v_log); idd = np.array(id_log)
    out = {}
    if ligar:
        def cruz(th):
            k = np.argmax(v >= th); return float(t[k]) if v[k] >= th else None
        t10, t90 = cruz(0.1*VIN), cruz(0.9*VIN)
        out = {"t_10%_ms": None if t10 is None else round(t10*1e3, 2),
               "t_90%_ms": None if t90 is None else round(t90*1e3, 2),
               "I_pico_chave_A": round(Imax, 2), "E_chave_J": round(E, 3), "Vsg_final_V": round(float(vsd*0 + (VIN-G)), 2)}
    else:
        abaixo = idd < 0.1*Iload_off
        abaixo[0] = False
        if abaixo.any():
            k = int(np.argmax(abaixo)); tc = round(float(t[k])*1e3, 2)
        else:
            tc = f"> {T*1e3:.0f}"
        out = {"t_corte_90%_ms": tc, "E_chave_J": round(E, 3)}
    return out, (t, v, np.array(g_log), idd)

CASOS = {
 "carro como está (100k/10k, 270 nF G-S, sem soft-start)": dict(R1=100e3, R2=10e3, C1=270e-9),
 "C2 330 nF + 1 k G-D SEM diodo (armadilha)":            dict(R1=22e3, R2=22e3, C1=100e-9, C2=330e-9, diodo=False),
 "recomendado: diodo + R4 100 k para VIN":               dict(R1=22e3, R2=22e3, C1=100e-9, C2=330e-9, r4_para="VIN"),
 "ERRADO: diodo + R4 100 k para GND":                    dict(R1=22e3, R2=22e3, C1=100e-9, C2=330e-9, r4_para="GND"),
}
R = {}
curvas = {}
for VIN in (16.8, 13.0):
    for nome, p in CASOS.items():
        on, c_on = simula(VIN, ligar=True, T=60e-3, **p)
        off, c_off = simula(VIN, ligar=False, T=150e-3 if ("SEM diodo" in nome or "carro" in nome) else 40e-3, **p)
        R[f"{nome} @ {VIN} V"] = {"ligar": on, "desligar": off}
        if VIN == 16.8: curvas[nome] = (c_on, c_off)
json.dump(R, open("pmos_transiente.json", "w"), indent=1, ensure_ascii=False)
for k_, v_ in R.items():
    print(f"{k_[:58]:58s} | on: t90={v_['ligar']['t_90%_ms']} ms Ipk={v_['ligar']['I_pico_chave_A']} A E={v_['ligar']['E_chave_J']} J Vsg={v_['ligar']['Vsg_final_V']} | off: {v_['desligar']['t_corte_90%_ms']} ms E={v_['desligar']['E_chave_J']} J")

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
for nome, (c_on, c_off) in curvas.items():
    lab = nome.split(":")[0] if ":" in nome else nome.split("(")[0].strip()
    ax[0].plot(c_on[0]*1e3, c_on[1], lw=1.3, label=lab)
    ax[1].plot(c_off[0]*1e3, c_off[3], lw=1.3, label=lab)
ax[0].set_title("Ligar: tensão na saída (VIN = 16,8 V)"); ax[0].set_xlabel("ms"); ax[0].set_ylabel("V"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=7)
ax[1].set_title("Desligar com 10 A: corrente na chave"); ax[1].set_xlabel("ms"); ax[1].set_ylabel("A"); ax[1].set_xlim(0, 40); ax[1].grid(alpha=.3)
fig.tight_layout(); fig.savefig("v31_pmos_transiente.png", dpi=140)
