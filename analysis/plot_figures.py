"""Regenerate thesis Figures 4.1 to 4.5 from the raw CSVs into figures/.
Usage:  python3 analysis/plot_figures.py
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import load, SYSTEMS, ROOT
OUT = os.path.join(ROOT, 'figures'); os.makedirs(OUT, exist_ok=True)
COL = {'CACHE': '#2ca02c', 'DO_NOT_CACHE': '#d62728', 'BORDERLINE': '#ff7f0e'}
MK = {'iTeams': 'o', 'Khairat': 's', 'VBS': '^'}
data = {s: load(s) for s in SYSTEMS}
NAME = {'iTeams': 'iTeams', 'Khairat': 'Khairat', 'VBS': 'VBS'}

def scatter(s, fname, figno):
    R = data[s]; fig, ax = plt.subplots(figsize=(13.35, 8.10), dpi=100)
    for c in COL:
        pts = [v for v in R.values() if v['cls'] == c]
        if pts:
            ax.scatter([v['cold'] for v in pts], [v['mean'] for v in pts], color=COL[c], edgecolor='black', linewidth=0.6, s=70, label=c, zorder=3)
    lab = [v for v in R.values() if v['cls'] != 'CACHE']
    for i, v in enumerate(sorted(lab, key=lambda v: v['mean'])):
        ax.annotate(v['rel'], xy=(v['cold'], v['mean']), xytext=(v['cold'] * 1.3, -12 - 9 * i), fontsize=9,
                    arrowprops=dict(arrowstyle='-', color='#888', lw=0.7))
    ax.axhline(0, color='gray', ls='--', lw=1, zorder=1); ax.set_xscale('log')
    ax.set_xlabel('Cold Access Time - mean of 10 runs (ms, log scale)'); ax.set_ylabel('Speedup (%) - mean of 10 runs')
    ax.set_title(f'{NAME[s]}: Cold Access Time vs Caching Speedup (n={len(R)} relationships, Equation 4.1 decision, 10 runs each)', fontweight='bold')
    ax.grid(True, which='both', ls=':', lw=0.5, alpha=0.6); ax.legend(loc='lower right', framealpha=0.9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, fname), dpi=100); plt.close(fig)

scatter('iTeams', 'fig4_1_iteams.png', '4.1')
scatter('Khairat', 'fig4_2_khairat.png', '4.2')
scatter('VBS', 'fig4_3_vbs.png', '4.3')

fig, ax = plt.subplots(figsize=(14.85, 8.85), dpi=100)
for s, R in data.items():
    ax.scatter([v['cold'] for v in R.values()], [v['mean'] for v in R.values()], c=[COL[v['cls']] for v in R.values()],
               marker=MK[s], edgecolor='black', linewidth=0.6, s=70, label=f'{s} (n={len(R)})', zorder=3)
ax.axhline(0, color='gray', ls='--', lw=1, zorder=1); ax.set_xscale('log')
ax.set_xlabel('Cold Access Time, mean of 10 runs (ms, log scale)'); ax.set_ylabel('Speedup (%)')
ax.set_title('Cold Access Time (log scale) vs Speedup % - iTeams, Khairat, and VBS combined\n(marker shape = system, colour = Equation 4.1 decision: green=CACHE, red=DO_NOT_CACHE, orange=BORDERLINE)', fontweight='bold', fontsize=11)
ax.grid(True, which='both', ls=':', lw=0.5, alpha=0.6); ax.legend(loc='lower right', framealpha=0.9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'fig4_4_combined.png'), dpi=100); plt.close(fig)

import matplotlib.ticker
# Figure 4.5 (redrawn in v1.4.2: larger labels, labels placed so they do not overlap, 300 dpi; values unchanged)
plt.rcParams.update({'font.size': 10})
fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.9), sharey=True)
POS = {('iTeams', 'PushNotification.daerah'): (12, 2.4),
       ('Khairat', 'Register.sponsorUser'): (9, 7.0), ('Khairat', 'Register.paymentVerifiedBy'): (10, 3.9),
       ('Khairat', 'Register.approvedByAjk'): (11, 2.15),
       ('Khairat', 'Register.sponsorHubungan'): (6, 0.40), ('Khairat', 'DeathClaim.dependent'): (6, 0.13)}
for ax, (s, R) in zip(axes, data.items()):
    rs = sorted(R.items(), key=lambda kv: abs(kv[1]['d']))
    ax.scatter(range(len(rs)), [abs(v['d']) for k, v in rs], c=[COL[v['cls']] for k, v in rs], s=34, edgecolors='black', linewidths=0.5, zorder=3)
    ax.axhline(1.0, color='black', ls='--', lw=1.1)
    ax.text(0.97, 0.30, 'minimum detectable |d| = 1.0\n(n = 10, \u03b1 = 0.05, power = 0.80)', transform=ax.transAxes, ha='right', fontsize=9)
    for j, (k, v) in enumerate(rs):
        if v['cls'] == 'CACHE': continue
        dx, ty = POS[(s, k)]
        ax.annotate(k, xy=(j, abs(v['d'])), xytext=(j + dx, ty), fontsize=9.5, color='#222', va='center',
                    bbox=dict(boxstyle='square,pad=0.1', fc='white', ec='none', alpha=0.85),
                    arrowprops=dict(arrowstyle='-', color='#888', lw=0.7))
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); ax.set_yscale('log'); ax.set_ylim(0.04, 600)
    ax.set_title(f'{s} (n = {len(rs)} relationships)', fontsize=11.5)
    ax.set_xlabel('Relationships (sorted by |d|)'); ax.grid(alpha=0.25, which='both')
axes[0].set_ylabel("Absolute effect size |Cohen's d| (log scale)")
h = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=c, markeredgecolor='black', markersize=8, label=l) for l, c in COL.items()]
fig.legend(handles=h, loc='upper center', ncol=3, bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(OUT, 'fig4_5_effect_size.png'), dpi=300); plt.close(fig)
print('figures written to', OUT)
