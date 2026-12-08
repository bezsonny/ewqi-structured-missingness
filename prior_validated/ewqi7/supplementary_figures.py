from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
r=pd.read_csv(p/'risk_coverage.csv');r=r[r.method.eq('Random forest')]
for metric,label,name in [('MAE','MAE of EWQI7','fig5_risk_coverage'),('under','Underclassification among accepted events (%)','fig6_underclassification')]:
 fig,ax=plt.subplots(figsize=(6.7,4.2))
 for period,g in r.groupby('test',sort=False):
  g=g.sort_values('accepted');ax.plot(g.accepted*100,g[metric]*(100 if metric=='under' else 1),marker='o',label=period)
 ax.set(xlabel='Accepted simulated incomplete records (%)',ylabel=label,xlim=(0,105));ax.legend(frameon=False);fig.tight_layout();fig.savefig(p/(name+'.png'),dpi=300);fig.savefig(p/(name+'.svg'));plt.close(fig)
d=pd.read_csv(p/'parameter_errors.csv');d=d[(d.test=='Recent')&(d.scenario=='Empirical')];fig,ax=plt.subplots(figsize=(7,4));d.pivot(index='parameter',columns='method',values='MAE_ref').reindex(['Hlorid','Sulfat','Amoniy','Nitrit','Nitrat','Fosfat']).rename(index={'Hlorid':'Chloride','Sulfat':'Sulfate','Amoniy':'Ammonium','Nitrit':'Nitrite','Nitrat':'Nitrate','Fosfat':'Phosphate'}).plot.bar(ax=ax,rot=20);ax.set(ylabel='MAE / reference concentration',xlabel='');ax.legend(frameon=False);fig.tight_layout();fig.savefig(p/'fig7_parameter_errors.png',dpi=300);fig.savefig(p/'fig7_parameter_errors.svg');plt.close(fig)
