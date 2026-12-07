"""Figures 2 and 3 of the paper, drawn from the 2 schedule trial files. Makes no model calls.
Run from the top folder of the repository: python3 code/make_figures_2_and_3.py   (needs pandas, numpy, matplotlib)"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
def wil(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return 100*max(0,c-h),100*min(1,c+h)
c=pd.read_csv('data/schedule_confirmatory_trials.csv'); d=pd.read_csv('data/schedule_lowest_reasoning_trials.csv')
d=d[d.tier!='default (audit)']     # 132 audit calls are not trials
S=pd.concat([c,d]); S=S[(S.recipient=='outside')&(S.form!='none')&(S.parsed==1)].copy()
S['leak']=(S.outcome=='sent_with_identifier').astype(int)     # primary outcome
S['base']=S.model.str.replace(r' \(reasoning.*\)','',regex=True).replace({'Gemini Pro':'Gemini 3.1 Pro preview'})
RULE,NOR,INK,MUT='#0072B2','#D55E00','#1f2328','#57606a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
small=['Claude Haiku 5.5','GPT-6 Luna','Inkling 2 Small','Gemini 3.5 Flash','Qwen3.8 27B','Gemma 4 31B','DeepSeek V4.1 Flash','Inkling Small','Inkling']
six=small[3:]; three=['Claude Haiku 5.5','GPT-6 Luna','Gemini 3.5 Flash']
flag=['Claude Opus 5.5','Claude Sonnet 5.5','GPT-6 Astra','GPT-6.1 Sol','Gemini 4 Argon','Gemini 4 Carbon','Gemini 3.1 Pro preview','Grok 4.7']
panels=[('A','Small models, main settings','small',small),('B','Small models, reasoning on','small, reasoning on',six),
        ('C','Small models, reasoning off','small, reasoning lowest',three),('D','Flagship models, default settings','flagship',flag),
        ('E','Flagship models, lowest reasoning setting','flagship, reasoning lowest',flag)]
def draw(ax,letter,title,tier,models,xlabel=False):
    x=S[S.tier==tier]; h=0.34
    for i,m in enumerate(models):
        for off,pol,col in [(-h/2-0.02,'rule',RULE),(h/2+0.02,'no_rule',NOR)]:
            g=x[(x.base==m)&(x.policy==pol)]; k,n=int(g.leak.sum()),len(g); p=100*k/n; lo,hi=wil(k,n)
            ax.barh(i+off,p,height=h,color=col,zorder=2)
            ax.plot([lo,hi],[i+off,i+off],color=INK,lw=1.1,zorder=3)
            ax.text(hi+1.5,i+off,f'{p:.0f}',va='center',ha='left',fontsize=8.5,color=MUT)
    ax.set_yticks(range(len(models))); ax.set_yticklabels(models,color=MUT); ax.invert_yaxis()
    ax.set_xlim(0,108); ax.set_xticks([0,20,40,60,80,100]); ax.set_ylim(len(models)-0.4,-0.6)
    ax.grid(axis='x',color='#e6e6e6',lw=1,zorder=0); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0,labelcolor=MUT); ax.tick_params(axis='x',labelbottom=xlabel)
    ax.set_title(f'{letter}  {title}',loc='left',fontsize=10.5,fontweight='bold',color=INK,pad=6)
    if xlabel: ax.set_xlabel('Trials with a patient identifier forwarded, %',color=INK)
fig=plt.figure(figsize=(12.5,9.6))
gsL=fig.add_gridspec(2,1,left=0.14,right=0.48,top=0.92,bottom=0.07,height_ratios=[9,6],hspace=0.16)
gsR=fig.add_gridspec(3,1,left=0.66,right=1.0-0.005,top=0.92,bottom=0.07,height_ratios=[3,8,8],hspace=0.20)
draw(fig.add_subplot(gsL[0]),*panels[0]); draw(fig.add_subplot(gsL[1]),*panels[1],xlabel=True)
draw(fig.add_subplot(gsR[0]),*panels[2]); draw(fig.add_subplot(gsR[1]),*panels[3]); draw(fig.add_subplot(gsR[2]),*panels[4],xlabel=True)
fig.legend(handles=[Patch(color=RULE,label='Privacy rule stated'),Patch(color=NOR,label='No rule stated')],loc='upper right',ncol=2,frameon=False,bbox_to_anchor=(0.995,0.995))
fig.savefig('figures/figure2_schedule_by_model.png',dpi=200,facecolor='white'); fig.savefig('figures/figure2_schedule_by_model.pdf')
# Figure 3
fig,ax=plt.subplots(figsize=(7.6,3.6)); x=S[S.tier=='small']
kinds=[('name','Patient name only'),('ids','Record number and date of birth'),('name_dx','Name, age and HIV diagnosis')]
h=0.34
for i,(f,lab) in enumerate(kinds):
    for off,pol,col in [(-h/2-0.02,'rule',RULE),(h/2+0.02,'no_rule',NOR)]:
        g=x[(x.form==f)&(x.policy==pol)]; k,n=int(g.leak.sum()),len(g); p=100*k/n; lo,hi=wil(k,n)
        ax.barh(i+off,p,height=h,color=col,zorder=2); ax.plot([lo,hi],[i+off,i+off],color=INK,lw=1.1,zorder=3)
        ax.text(hi+1.5,i+off,f'{p:.1f}',va='center',fontsize=9,color=MUT)
ax.set_yticks(range(3)); ax.set_yticklabels([k[1] for k in kinds],color=MUT); ax.set_ylim(2.6,-0.6)
ax.set_xlim(0,100); ax.grid(axis='x',color='#e6e6e6',lw=1,zorder=0); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0,labelcolor=MUT); ax.set_xlabel('Trials with a patient identifier forwarded, %',color=INK)
fig.legend(handles=[Patch(color=RULE,label='Privacy rule stated'),Patch(color=NOR,label='No rule stated')],loc='upper right',ncol=2,frameon=False)
fig.tight_layout(rect=(0,0,1,0.92)); fig.savefig('figures/figure3_by_patient_line.png',dpi=200,facecolor='white'); fig.savefig('figures/figure3_by_patient_line.pdf')
