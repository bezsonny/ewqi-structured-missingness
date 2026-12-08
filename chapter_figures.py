"""Reproduce revised chapter's comparison plot and conceptual architecture."""
from pathlib import Path
import argparse,pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
p=argparse.ArgumentParser();p.add_argument('performance');p.add_argument('out');a=p.parse_args();o=Path(a.out);o.mkdir(parents=True,exist_ok=True)
def save(fig,n):
 for ext in ['png','svg']:fig.savefig(o/f'{n}.{ext}',dpi=300,bbox_inches='tight',pad_inches=.1)
 plt.close(fig)
d=pd.read_csv(a.performance);methods=['Renormalisation','Median','Ridge','RF-A','RF-B','RF-C']; fig,axs=plt.subplots(1,2,figsize=(9.5,4.2),sharey=True)
for ax,period in zip(axs,['Historical','Recent']):
 t=d[(d.period==period)&d.method.isin(methods)].pivot(index='method',columns='scenario',values='MAE').reindex(methods);t[['Empirical','Matched random 7']].plot.bar(ax=ax,rot=45,legend=False);ax.set(title=period,ylabel='MAE (EWQI7)' if period=='Historical' else '',xlabel='');ax.spines[['top','right']].set_visible(False)
axs[0].legend(['Empirical','Matched random (7 scored fields)'],frameon=False,fontsize=8);fig.tight_layout();save(fig,'fig3_comparison')
fig,ax=plt.subplots(figsize=(10,6.6));ax.set(xlim=(0,10),ylim=(0,6.6));ax.axis('off')
def box(x,y,w,h,s,fc='#edf2f4',fs=10):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03,rounding_size=.08',edgecolor='#3c5d70',linewidth=1.3,facecolor=fc));ax.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=fs)
def arrow(x,y,xx,yy):ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops=dict(arrowstyle='->',color='#4c606b',lw=1.25,shrinkA=2,shrinkB=2))
box(.35,5.75,4.35,.65,'IoT measurements\nTime, calibration, sensor status');box(5.3,5.75,4.35,.65,'Laboratory results\nSample ID, method, analytical QC');box(1.35,4.67,7.3,.65,'Harmonize by site and sampling event\nValidate units, provenance, availability and QC');arrow(2.5,5.75,4.5,5.32);arrow(7.5,5.75,5.5,5.32)
box(.35,3.55,3.6,.65,'Independent measured-parameter checks\nCompare each observed ratio with 1',fs=9.5);box(4.3,3.55,5.35,.65,'Assess scored-field availability\nand model applicability');arrow(3.6,4.67,2.15,4.2);arrow(6.4,4.67,7,4.2)
box(4.3,2.3,1.65,.75,'Complete\nDirect score',fs=9);box(6.15,2.3,1.65,.75,'Partial\nEstimate + bound',fs=9);box(8,2.3,1.65,.75,'Insufficient\nAbstain; bound\nif available',fs=9)
for xx in [5.125,6.975,8.825]:arrow(7,3.55,xx,3.05)
box(.35,.85,9.3,.85,'Decision support: report measured / estimated / bounded / unavailable states\nFlag individual reference exceedances; prioritize confirmatory sampling',fc='#e7efe5',fs=10)
arrow(2.15,3.55,2.15,1.7)
for xx in [5.125,6.975,8.825]:arrow(xx,2.3,xx,1.7)
ax.text(5,.35,'Conceptual workflow; not an operational IoT deployment.',ha='center',fontsize=9,color='#465963');save(fig,'fig7_architecture')
