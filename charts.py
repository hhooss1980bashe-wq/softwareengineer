import matplotlib.pyplot as plt
import numpy as np
from data import METRICS

KINDS=['Histogram','Box plot','Bar chart','Scatter plot','Heatmap','Hourly profile','Monthly trend']
def chart(df, kind, y='cnt', group='Season', x='temp', bins=18):
    fig, ax = plt.subplots(figsize=(9,4.25),layout='constrained')
    teal, navy = '#007E78','#123350'
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#E1E9EB')
    ax.spines[['top','right']].set_visible(False)
    ax.set_ylabel(y)
    groups = df.groupby(group,sort=group not in ['Season','Weather'],observed=True)[y]
    if kind=='Histogram':
        ax.hist(df[y],bins=bins,color=teal,edgecolor='white')
        ax.set(xlabel=y,ylabel='Observations')
    elif kind=='Box plot':
        pairs=list(groups)
        ax.boxplot([v for k,v in pairs],tick_labels=[str(k) for k,v in pairs],
                   patch_artist=True,boxprops=dict(facecolor='#9FDCD5'),medianprops=dict(color=navy,lw=2))
        ax.tick_params(axis='x',labelrotation=18)
    elif kind=='Bar chart':
        m=groups.mean()
        bars=ax.bar(m.index.astype(str),m,color=teal,width=.64)
        ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=9)
        ax.set_ylabel('Mean '+y)
        ax.margins(y=.17)
        ax.tick_params(axis='x',labelrotation=15)
    elif kind=='Scatter plot':
        ax.scatter(df[x],df[y],color=teal,s=11,alpha=.45)
        ax.set_xlabel(x)
    elif kind=='Heatmap':
        cols=list(dict.fromkeys([y,x,'temp','hum','windspeed','cnt']))
        c=df[cols].corr()
        ax.grid(False)
        im=ax.imshow(c,cmap='BrBG',vmin=-1,vmax=1,aspect='auto')
        ax.set(xticks=range(len(c)),yticks=range(len(c)),xticklabels=cols,yticklabels=cols,ylabel='')
        for (i,j),v in np.ndenumerate(c.values):
            ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if abs(v)>.55 else navy)
        fig.colorbar(im,ax=ax)
    elif kind=='Hourly profile':
        for label,part in df.groupby('Day type'):
            m=part.groupby('hr')[y].mean()
            ax.plot(m.index,m,marker='o',ms=4,label=label,color=teal if label=='Working' else '#C2651D')
        ax.set(xticks=range(0,24,2),xlabel='Hour of day',ylabel='Mean '+y)
        ax.legend(frameon=False)
    else:
        m=df.set_index('dteday')[y].resample('MS').mean()
        ax.plot(m.index,m,color=teal,marker='o')
        ax.set_ylabel('Mean '+y)
        ax.tick_params(axis='x',labelrotation=20)
    return fig
