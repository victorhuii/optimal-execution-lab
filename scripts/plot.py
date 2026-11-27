"""Optional documentation plot: requires matplotlib, not a runtime dependency."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1];report=json.loads((root/'docs/evaluation.json').read_text());rows=[r for r in report['schedules'] if r['scenario']=='constant']
fig,axes=plt.subplots(1,2,figsize=(12,4.7),layout='constrained');colors=['#999999','#7f9bab','#497a98','#286b67','#a46c31']
for row,color in zip(rows,colors):
    m=row['metrics'];axes[0].step([0,*range(60),60],[10000,*m['inventory_after_trade'],0],where='post',color=color,label=f"λ={m['risk_aversion']:g}")
axes[0].set(title='Same hypothetical market · different risk aversion',xlabel='Elapsed minutes',ylabel='Remaining shares');axes[0].legend(frameon=False)
axes[1].plot([r['metrics']['standard_deviation'] for r in rows],[r['metrics']['expected_cost'] for r in rows],color='#286b67',marker='o')
for row in (rows[0],rows[-1]):
    m=row['metrics'];axes[1].annotate(f"λ={m['risk_aversion']:g}",(m['standard_deviation'],m['expected_cost']),xytext=(7,7),textcoords='offset points',fontsize=9)
axes[1].set(title='Model cost–risk tradeoff',xlabel='Implementation shortfall standard deviation (currency)',ylabel='Expected implementation shortfall (currency)')
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2)
fig.suptitle('Optimal Execution Lab',fontsize=16);fig.supxlabel('Hypothetical inputs · continuous-share relaxation · not calibrated execution results',fontsize=9)
out=root/'docs/assets';out.mkdir(exist_ok=True,parents=True);fig.savefig(out/'execution-study.png',dpi=160);fig.savefig(out/'execution-study.svg')
