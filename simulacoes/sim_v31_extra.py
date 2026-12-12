"""v3.1 – complementos: (1) tensão do trilho com dropout do step-down, (2) triagem do fusível 10 A
contra os perfis simulados, (3) dimensionamento do shunt do INA226.
Reaproveita as funções de ../sim3/sim_v3.py (executa só a parte de definições).
[F] fonte  [P] premissa  [C] calculado aqui."""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
src = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "sim_v3.py")).read()
exec(src.split("# ---------------- Monte Carlo do fator s")[0])   # define isv, cenario_walk, cenario_up, etc.
R = {}
# ---------- (1) dropout ----------
VSET = 15.5                                  # [F] doc da equipe
VBAT = np.linspace(13.2, 16.8, 37)           # [P] 4S de 3,3 a 4,2 V/célula, sem afundamento por carga
DROP = {"1 V [P]": 1.0, "2 V [P]": 2.0, "3 V [F: anúncio de módulo LM25116]": 3.0}
R["trilho_V"] = {}
for nome, vd in DROP.items():
    vr = np.minimum(VSET, VBAT - vd)
    R["trilho_V"][nome] = {f"Vbat={vb:.1f}": round(float(min(VSET, vb - vd)), 2) for vb in (16.8, 15.6, 14.8, 14.0, 13.2)}
for vr in (15.5, 14.8, 13.8, 13.0, 12.0):
    R.setdefault("teto_stall_por_tensao", {})[f"{vr} V"] = {"I_stall_servo_A": round(vr*1.4/12, 2), "teto_20_servos_A": round(20*vr*1.4/12, 1)}
# ---------- (2) fusível ATO 10 A (Littelfuse 257, tempos de abertura) ----------
FUS = [(1.35, 0.75, 600.0), (2.00, 0.15, 5.0), (3.50, 0.08, 0.5)]     # [F] (múltiplo, t_min s, t_max s)
def maior_trecho_acima(sig, lim, fs=500):
    acima = sig > lim; best = cur = 0
    for a in acima:
        cur = cur + 1 if a else 0; best = max(best, cur)
    return best/fs
s50, s95 = 0.50, 0.80        # serão substituídos pelos percentis reais abaixo
Mrng = np.random.default_rng(7); Mm = Mrng.uniform(3.0, 5.0, 400); Hh = Mrng.uniform(0.55, 0.70, 400)
S = (Mm*Hh)/(W["m"]*W["h"]); s50, s95 = float(np.percentile(S, 50)), float(np.percentile(S, 95))
perfis = {}
for rot, s in (("P50", s50), ("P95", s95)):
    e, f, gm, h = cenario_walk(s); perfis[f"andando {rot}"] = e + f + gm + h
    tu, A, B, C, D = cenario_up(s); perfis[f"levantar {rot}"] = A + B + C + D
R["fusivel_10A_triagem"] = {}
for nome, sig in perfis.items():
    linha = {"pico_A": round(float(sig.max()), 2)}
    for mult, tmin, tmax in FUS:
        dur = maior_trecho_acima(sig, 10*mult)
        linha[f">{int(mult*100)}% ({10*mult:.1f} A)"] = {"maior_trecho_s": round(dur, 3), "t_min_abertura_s": tmin,
                                                     "pode_abrir": bool(dur >= tmin)}
    R["fusivel_10A_triagem"][nome] = linha
# ---------- (3) INA226 ----------
R["ina226_shunt"] = {}
for rsh in (1e-3, 2e-3, 3e-3, 4e-3):
    R["ina226_shunt"][f"{rsh*1e3:.0f} mΩ"] = {"fundo_de_escala_A": round(81.92e-3/rsh, 1), "LSB_mA": round(2.5e-6/rsh*1e3, 3),
        "P_20A_W": round(20**2*rsh, 2), "queda_10A_mV": round(10*rsh*1e3, 1)}
json.dump(R, open("resultados_v31_extra.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))
# ---------- figura ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
for nome, vd in DROP.items():
    ax[0].plot(VBAT, np.minimum(VSET, VBAT - vd), lw=1.5, label=f"queda mínima {nome.split(' [')[0]}")
ax[0].axhline(14.8, ls="--", c="r", lw=1, label="máx. do MX-28 (14,8 V)")
ax[0].axhline(12.0, ls=":", c="k", lw=1, label="recomendado MX-28 (12 V)")
ax[0].set_xlabel("tensão da bateria 4S (V)"); ax[0].set_ylabel("trilho dos servos (V)")
ax[0].set_title("Trilho com dropout do step-down (premissas)"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=7)
tt = np.arange(len(perfis["levantar P95"]))/500
ax[1].plot(tt, perfis["levantar P50"], lw=1.2, label="levantar P50")
ax[1].plot(tt, perfis["levantar P95"], lw=1.2, label="levantar P95")
tw = np.arange(len(perfis["andando P95"]))/500
ax[1].plot(tw, perfis["andando P95"], lw=0.8, alpha=.7, label="andando P95")
ax[1].axhline(13.5, ls="--", c="r", lw=1, label="135% de 10 A (pode abrir após 0,75 s)")
ax[1].axhline(20, ls=":", c="r", lw=1, label="200% (pode abrir após 0,15 s)")
ax[1].set_xlabel("s"); ax[1].set_ylabel("A"); ax[1].set_title("Perfis simulados × fusível 10 A (ATO)")
ax[1].grid(alpha=.3); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig("v31_dropout_fusivel.png", dpi=140)
