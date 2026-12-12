"""
Marta – e-stop – simulações v3 (calibradas por literatura).
Nada aqui substitui medição. Cada número tem a origem marcada:
  [F] fonte publicada  [P] premissa nossa (trocar por medida)  [C] calculado aqui
Uso: python3 sim_v3.py  -> imprime tabelas, grava resultados_v3.json e figuras v3_*.png
"""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(7); g = 9.81
R = {}

# ---------------- dados de fonte ----------------
I0 = 0.10                                   # [F] MX-28 e-Manual: standby 100 mA
K  = (1.4 - I0) / 2.5                       # [F] stall 1.4 A / 2.5 N.m @12 V -> ~0.52 A/N.m
V_RAIL = 15.5                               # [F] doc da equipe (step-down)
I_STALL = V_RAIL / (12/1.4)                 # [C] ~1.81 A (extrapolação ôhmica)
TAU_STALL = 3.1 * V_RAIL/14.8               # [C] ~3.25 N.m (extrapolado de 3.1 N.m @14.8 V)
# Wolfgang-OP (Bestmann, tese UHH, Tab. 3.6, sem PEA): torque de joelho [N.m]
W = dict(m=7.1, h=0.825, walk_mean=2.47, walk_max=9.4, stand_mean=0.48,
         up_mean=1.85, up_max=7.58)          # [F]

def isv(t): return np.minimum(I0 + K*np.abs(t), I_STALL)

# ---------------- forma temporal da caminhada (unitária) ----------------
def shapes(dyn, T=0.6, fs=500, dur=3.0):
    t = np.arange(0, dur, 1/fs); n = len(t)
    knee = {"E": np.zeros(n), "D": np.zeros(n)}; leg = {"E": np.zeros((n,6)), "D": np.zeros((n,6))}
    for k, tk in enumerate(t):
        ph = (tk % (2*T))/(2*T); s = np.sin(2*np.pi*ph)
        d = 1 + (dyn-1)*abs(np.sin(2*np.pi*ph))**8
        for L, ap in (("E", s >= 0), ("D", s < 0)):
            if ap:  # apoio: [hip_p, knee, ank_p, hip_r, ank_r, yaw]
                v = np.array([1.0, 1.3, 1.0, 1.1, 1.1, 0.1])*d
            else:   # balanço
                v = np.array([0.25, 0.25, 0.08, 0.05, 0.05, 0.03])*d
            leg[L][k] = v; knee[L][k] = v[1]
    return t, leg, knee

def calibra_dyn(target_ratio):
    best = None
    for dyn in np.linspace(1.0, 14.0, 261):
        _, _, kn = shapes(dyn, dur=1.2)
        r = kn["E"].max()/kn["E"].mean()
        if best is None or abs(r-target_ratio) < abs(best[1]-target_ratio): best = (dyn, r)
    return best[0]

ratio_W = W["walk_max"]/W["walk_mean"]      # [C] ~3.8
DYN = calibra_dyn(ratio_W)
t, LEG, KN = shapes(DYN)

def cenario_walk(s):
    """s = fator de escala de torque Marta/Wolfgang  (∝ massa × altura)  [P]"""
    kappa = (W["walk_mean"]*s)/KN["E"].mean()
    out = {}
    for L in ("E","D"):
        out[L] = isv(LEG[L]*kappa).sum(axis=1)
    arms = 6*isv(0.10*s/0.41*np.abs(np.sin(2*np.pi*t/1.2)))
    head = np.full_like(t, 2*isv(0.05))
    return out["E"], out["D"], arms, head

def cenario_stand(s):
    tau = W["stand_mean"]*s
    legI = isv(np.array([tau, tau, tau, 0.3*tau, 0.3*tau, 0.05])).sum()
    return legI, legI, 6*isv(0.05), 2*isv(0.05)

def cenario_up(s, dur=2.0, fs=500):
    tt = np.arange(0, dur, 1/fs); u = tt/dur
    env = np.sin(np.pi*u)**0.6
    knee = W["up_max"]*s*env                           # pico do joelho escalado [F]+[P]
    leg = isv(knee) + isv(knee) + isv(0.7*knee) + 2*isv(0.15*knee) + isv(0.05)  # hip, knee, ankle, rolls, yaw
    sh = 0.5*knee                                      # ombro ~ metade do joelho [P]
    arms = 2*isv(sh) + 2*isv(0.5*sh) + 2*isv(0.1)
    return tt, leg, leg.copy(), arms, np.full_like(tt, 2*isv(0.05))

# ---------------- Monte Carlo do fator s ----------------
N = 400
M = rng.uniform(3.0, 5.0, N)          # [P] massa da Marta (kg) — A DEFINIR
H = rng.uniform(0.55, 0.70, N)        # [P] altura (m) — A DEFINIR
S = (M*H)/(W["m"]*W["h"])             # [C]
res = {k: [] for k in ["st_tot","wk_avg","wk_pk","wk_leg_avg","wk_leg_pk","up_pk","up_leg_pk","wk_avg_200"]}
for s in S:
    a,b,c,d = cenario_stand(s); res["st_tot"].append(a+b+c+d)
    e,f,gm,h = cenario_walk(s); tot = e+f+gm+h
    res["wk_avg"].append(tot.mean()); res["wk_pk"].append(tot.max())
    res["wk_leg_avg"].append(e.mean()); res["wk_leg_pk"].append(e.max())
    res["wk_avg_200"].append(np.convolve(tot, np.ones(100)/100, "valid").max())
    _, A, B, C, D = cenario_up(s); T_ = A+B+C+D
    res["up_pk"].append(T_.max()); res["up_leg_pk"].append(A.max())
q = lambda x: [round(float(v),2) for v in np.percentile(x,[5,50,95])]
_,_,knc = shapes(DYN, dur=1.2)
R["calibracao"] = {"dyn_ajustado": round(float(DYN),2), "razao_pico_media_joelho_W": round(ratio_W,2), "razao_obtida_modelo": round(float(knc["E"].max()/knc["E"].mean()),2),
                   "fator_s_P5_P50_P95": q(S)}
R["correntes_A_P5_P50_P95"] = {k: q(v) for k,v in res.items()}
R["teto_teorico"] = {"I_stall_servo_15V5": round(I_STALL,2), "total_20": round(20*I_STALL,1), "perna_6": round(6*I_STALL,1)}

# âncoras de autonomia publicadas (ordem de grandeza; inclui computador)
R["ancoras_autonomia"] = {
  "DARwIn-OP 11.1V 1000mAh ~30min [F]": {"I_media_total_A": 2.0},
  "OP2/OP3 11.1V 1800mAh ~30min [F]": {"I_media_total_A": 3.6},
  "Wolfgang-OP 22.2V 3500mAh 25min em pé / 10min andando [F]": {"I_media_em_pe_A": 8.4, "I_media_andando_A": 21.0},
}

# ---------------- queda de tensão no daisy-chain da perna ----------------
def queda_perna(I_servos, r_fio=0.053, l_seg=0.15, r_contato=0.010):
    """I_servos: corrente de cada servo (ordem da placa para o pé). r_fio 22 AWG ~53 mΩ/m [F/a];
    l_seg comprimento por trecho [P]; r_contato por contato [P]. Ida+volta."""
    Iacc = np.cumsum(I_servos[::-1])[::-1]       # corrente em cada trecho
    r_seg = 2*(r_fio*l_seg + 2*r_contato)
    return float((Iacc*r_seg).sum()), float(Iacc[0])
Ileg_pk = np.array([1.0,1.4,1.0,0.6,0.6,0.2])*1.0
R["daisy_chain"] = {}
for nome, Ivec in {"andando_pico_tipico":np.array([0.9,1.3,0.9,0.5,0.5,0.15]),
                   "6_servos_em_stall":np.full(6,I_STALL)}.items():
    dv, i1 = queda_perna(Ivec)
    R["daisy_chain"][nome] = {"queda_V":round(dv,2), "corrente_no_1o_conector_A":round(i1,2),
                              "limite_conector_Molex_22-03-5035_A":3.0}

# ---------------- chave P-MOSFET: gate e inrush ----------------
def pmos(V, R1, R2, Cgs_ext, Cgd_ext, steer=False, Ciss=14.4e-9, Crss=0.18e-9, Vth=1.7, Vpl=2.3, Cload=1500e-6, Iload=10.0, Vgs_max=16.0):
    """steer=True: Cgd externo em série com diodo -> só atua no LIGAR (desligar fica rápido)."""
    Vgs_on = V*R1/(R1+R2)
    Cgd_off = 0 if steer else Cgd_ext
    tau_off = R1*(Cgs_ext+Ciss+Cgd_off)
    t_pl = tau_off*np.log(Vgs_on/Vpl)                  # até chegar ao platô
    Ig_off = Vpl/R1                                    # corrente que descarrega o Miller
    t_miller = (Crss+Cgd_off)*V/Ig_off                 # duração do platô no desligar
    E_res = V*Iload*t_miller/6; E_ind = V*Iload*t_miller/2
    Ig_on = (V-Vpl)/R2 - Vpl/R1
    dvdt = Ig_on/(Crss+Cgd_ext)
    return dict(Vgs_on=round(Vgs_on,2), margem_Vgs=round(Vgs_max-Vgs_on,2),
                atraso_ate_platô_ms=round(t_pl*1e3,1), platô_Miller_ms=round(t_miller*1e3,2),
                E_off_J_carga_resistiva=round(E_res,3), E_off_J_pior_caso_indutivo=round(E_ind,3),
                dVdt_ligar_V_por_ms=round(dvdt/1e3,2), I_inrush_A=round(min(Cload*dvdt,999),1), Cload_uF=Cload*1e6)
R["pmos"] = {
 "carro_como_esta_(100k/10k, 270nF G-S)": pmos(16.8,100e3,10e3,270e-9,0),
 "Cgd_sem_diodo_(22k/22k, 330nF G-D)_ARMADILHA": pmos(16.8,22e3,22e3,100e-9,330e-9),
 "recomendado_(22k/22k, 330nF+1k G-D com diodo)": pmos(16.8,22e3,22e3,100e-9,330e-9,steer=True),
 "recomendado_em_13V": pmos(13.0,22e3,22e3,100e-9,330e-9,steer=True),
}
R["rele"] = {"Metaltex_SB_12V": {"release_ms_max":5, "bobina_mA":85, "NA_28VCC_A":40, "max_cont_bobina_V_20C":20.2, "max_cont_bobina_V_85C":16.7},
             "Metaltex_ZX_12V": {"release_ms_max":10, "bobina_W":1.6, "NA_14VCC_A":40, "NA_28VCC_A":20},
             "SameSky_PR26_5V": {"release_ms":5, "bobina_mA":185, "contato":"30 A @ 30 VDC"},
             "Songle_SRD_05": {"carga_resistiva":"10 A 28-30 VDC", "carga_indutiva":"3 A 28 VDC (folha AgCdO)"}}

# ---------------- queda do robô: Cat 0 x Cat 1 ----------------
def queda(hcm, tilt0_deg=2.0):
    h = hcm/100; w = np.sqrt(g/h); th = np.radians(tilt0_deg); dth = 0.0; tt = 0; dt = 1e-4
    while th < np.radians(80):
        ddth = (g/h)*np.sin(th); dth += ddth*dt; th += dth*dt; tt += dt
    v = dth*h
    return round(tt,3), round(v,2)
R["queda_pendulo"] = {}
for hcm in (30, 22, 15):
    tq, v = queda(hcm)
    R["queda_pendulo"][f"CoM {hcm} cm"] = {"tempo_queda_s(2°->80°)":tq, "vel_CoM_m_s":v,
                                         "energia_J_por_kg": round(g*hcm/100,2)}

json.dump(R, open("resultados_v3.json","w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))

# ---------------- figuras ----------------
s50 = float(np.median(S))
e,f,gm,h = cenario_walk(s50); tu,A,B,C,D = cenario_up(s50)
fig, ax = plt.subplots(1,2, figsize=(11,3.8), gridspec_kw={"width_ratios":[1.6,1]})
ax[0].plot(t, e, lw=1, label="perna E"); ax[0].plot(t, f, lw=1, label="perna D")
ax[0].plot(t, e+f+gm+h, lw=1.6, c="k", label="total servos")
ax[0].axhline(10, ls="--", c="r", lw=1, label="fusível 10 A"); ax[0].axhline(3, ls=":", c="tab:orange", lw=1, label="conector 3 A")
ax[0].set_title(f"Andando – calibrado (s mediano = {s50:.2f})"); ax[0].set_xlabel("s"); ax[0].set_ylabel("A"); ax[0].legend(fontsize=7, ncol=3); ax[0].grid(alpha=.3)
ax[1].plot(tu, A, lw=1, label="por perna"); ax[1].plot(tu, A+B+C+D, lw=1.6, c="k", label="total")
ax[1].axhline(10, ls="--", c="r", lw=1); ax[1].axhline(3, ls=":", c="tab:orange", lw=1)
ax[1].set_title("Levantando do chão – calibrado"); ax[1].set_xlabel("s"); ax[1].legend(fontsize=7); ax[1].grid(alpha=.3)
fig.tight_layout(); fig.savefig("v3_correntes.png", dpi=140)

fig, ax = plt.subplots(figsize=(7.5,3.6))
cats = ["em pé","andando\nmédia","andando\npico","levantar\npico","teto 20\nem stall"]
p = [q(res["st_tot"]), q(res["wk_avg"]), q(res["wk_pk"]), q(res["up_pk"]), [20*I_STALL]*3]
mid = [x[1] for x in p]; lo = [x[1]-x[0] for x in p]; hi = [x[2]-x[1] for x in p]
ax.bar(cats, mid, yerr=[lo,hi], capsize=4, color=["#7aa","#58a","#36a","#a63","#bbb"])
ax.axhline(10, ls="--", c="r", lw=1, label="fusível servos 10 A"); ax.axhline(20, ls=":", c="k", lw=1, label="step-down 20 A")
ax.set_ylabel("A no trilho de 15,5 V"); ax.set_title("Corrente total dos servos: P5–P50–P95 (Monte Carlo de massa/altura)")
ax.legend(fontsize=8); ax.grid(axis="y", alpha=.3); fig.tight_layout(); fig.savefig("v3_envelope.png", dpi=140)

tt = np.linspace(0,0.12,2400)
def curva(R1,R2,Cgs,Cgd,V=16.8,Vth=1.7,Vpl=2.3):
    Vg0 = V*R1/(R1+R2); tau = R1*(Cgs+14.4e-9+Cgd); t_pl = tau*np.log(Vg0/Vpl)
    t_m = (0.18e-9+Cgd)*V/(Vpl/R1)
    return np.where(tt<t_pl, 10, np.where(tt<t_pl+t_m, 10*(1-(tt-t_pl)/max(t_m,1e-6)), 0))
fig, ax = plt.subplots(figsize=(7.5,3.3))
ax.plot(tt*1e3, np.where(tt<0.005,10,0), label="relé SB (release ≤5 ms)")
ax.plot(tt*1e3, curva(100e3,10e3,270e-9,0), label="P-MOS do carro (100k/270nF)")
ax.plot(tt*1e3, curva(22e3,22e3,100e-9,330e-9), ls=":", label="Cgd sem diodo (armadilha: corte lento)")
ax.plot(tt*1e3, curva(22e3,22e3,100e-9,0), label="recomendado: Cgd com diodo (só no ligar)")
ax.set_xlabel("ms após apertar"); ax.set_ylabel("A cortados (10 A)"); ax.grid(alpha=.3); ax.legend(fontsize=8)
ax.set_title("Tempo de corte estimado – conferir no osciloscópio"); fig.tight_layout(); fig.savefig("v3_corte.png", dpi=140)
