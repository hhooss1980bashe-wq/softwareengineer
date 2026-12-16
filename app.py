import streamlit as st
from scipy import stats
import numpy as np
import pandas as pd
from data import load, METRICS, GROUPS, unusual
from charts import KINDS, chart, plt

st.set_page_config(page_title='Capital Bikeshare | Statistics',layout='wide')
st.title('Bike sharing demand')
st.caption('Washington, DC  /  2011–2012  /  UCI Bike Sharing Dataset')
try:
    day,hour=load()
except (OSError,ValueError) as exc:
    st.error(str(exc))
    st.info('Add the original archive to dataset/ and reload this page.')
    st.stop()
unit=st.sidebar.radio('Observation',['Day','Hour'])
df=day if unit=='Day' else hour
year=st.sidebar.radio('Period',['Both years','2011','2012'])
if year!='Both years':
    df=df[df.yr==int(year)-2011]
st.sidebar.caption('cnt = total trips. temp, atemp, hum and windspeed are normalized. Other days include holidays and weekends.')
a,b,c=st.columns(3)
a.metric('Observations',f'{len(df):,}')
b.metric('Total rentals',f'{df.cnt.sum():,}')
c.metric('Mean per '+unit.lower(),f'{df.cnt.mean():,.1f}')
explore,visual,prob,lab=st.tabs(['Data explorer','Descriptive statistics & visuals','Probability calculator','Hypothesis testing lab'])
with explore:
    cols=st.multiselect('Preview columns',list(df),default=['dteday']+(['hr'] if unit=='Hour' else [])+['Season','Weather','Day type','cnt'])
    field=st.selectbox('Inspect variable',METRICS)
    mode=st.radio('Show rows',['All','Missing','IQR outliers'],horizontal=True)
    mask={'Missing':df[field].isna(),'IQR outliers':unusual(df[field]),'All':df.index==df.index}[mode]
    st.caption(f'{mask.sum():,} matching rows. Filters apply only to this preview. IQR flags use 1.5 times the middle half’s width.')
    st.dataframe(df.loc[mask,cols or [field]],hide_index=True)
    st.write('Summary for selected period')
    st.dataframe(df[METRICS].describe().T.assign(missing=df[METRICS].isna().sum()))
with visual:
    kind=st.selectbox('Chart',[k for k in KINDS if unit=='Hour' or k!='Hourly profile'])
    y=st.selectbox('Measure',METRICS)
    group=st.selectbox('Group by',GROUPS) if kind in ['Bar chart','Box plot'] else 'Season'
    x=st.selectbox('Horizontal variable',[v for v in METRICS if v!=y],index=2) if kind in ['Scatter plot','Heatmap'] else 'temp'
    bins=st.slider('Bins',5,60,18) if kind=='Histogram' else 18
    fig=chart(df,kind,y,group,x,bins)
    st.pyplot(fig)
    plt.close(fig)
    st.caption(f'Mean {df[y].mean():.3f} • Median {df[y].median():.3f} • Sample SD {df[y].std():.3f} • IQR flags {unusual(df[y]).sum()}')
    if kind in ['Box plot','Bar chart']:
        st.dataframe(df.groupby(group)[y].agg(['size','mean','median','std']))

with prob:
    cutoff=st.number_input('Event A • minimum rentals',0,value=5000 if unit=='Day' else 200)
    g=st.selectbox('Event B • category',GROUPS,index=1)
    v=st.selectbox('Category value',df[g].unique().tolist())
    A=df.cnt>=cutoff
    B=df[g]==v
    p=A.mean()
    st.write(f'P(A) = {p:.3%} • P(not A) = {1-p:.3%} • P(A and B) = {(A&B).mean():.3%}')
    st.write(f'P(A given B) = {(A&B).sum()} / {B.sum()} = {A[B].mean():.3%}')
    n=st.slider('Independent draws with replacement',1,100,7)
    k=st.slider('Exact successes',0,n,min(3,n))
    st.write(f'Binomial P(X = {k}) = {stats.binom.pmf(k,n,p):.4%}, expected successes = {n*p:.2f}, variance = {n*p*(1-p):.2f}.')
    st.write(f'Fitted normal probability above {cutoff-.5}: {stats.norm.sf(cutoff-.5,df.cnt.mean(),df.cnt.std()):.3%}. Compare with P(A).')
    st.caption('The half-unit correction approximates an integer count. Independent draws do not represent consecutive dates.')
with lab:
    test=st.selectbox('Test',['One-sample t','Welch independent t','ANOVA','Chi-square','Pearson','Spearman'])
    alpha=st.select_slider('Significance level',options=[.01,.05,.10],value=.05)
    if test!='Chi-square':
        metric=st.selectbox('Outcome',METRICS)
        values=df[metric]
    if test=='One-sample t':
        mu=st.number_input('Hypothesized mean',value=4000.0 if unit=='Day' else 180.0)
        null=f'mean {metric} equals {mu}'
        result=stats.ttest_1samp(values,mu)
    elif test=='Welch independent t':
        group=st.selectbox('Binary factor',['Day type','holiday'])
        parts=[part[metric] for _,part in df.groupby(group)]
        st.dataframe(df.groupby(group)[metric].agg(['mean','size']))
        null='both group means are equal'
        result=stats.ttest_ind(*parts,equal_var=False)
    elif test=='ANOVA':
        group=st.selectbox('Factor',['Season','Weather','mnth','weekday'])
        st.dataframe(df.groupby(group)[metric].agg(['mean','size','std']))
        null='all group means are equal'
        result=stats.f_oneway(*(part[metric] for _,part in df.groupby(group)))
    elif test=='Chi-square':
        a=st.selectbox('First category',['Season','Weather','Day type'])
        b=st.selectbox('Second category',[j for j in ['Season','Weather','Day type'] if j!=a])
        table=pd.crosstab(df[a],df[b])
        st.dataframe(table)
        null=f'{a} and {b} are independent'
        result=stats.chi2_contingency(table,correction=False)
        if result.expected_freq.min()<5:
            st.warning('Some expected counts are below five. The chi-square approximation may be unreliable.')
    else:
        second=st.selectbox('Second measurement',[j for j in METRICS if j!=metric],index=2)
        null=f'{test} correlation is zero'
        result=(stats.pearsonr if test=='Pearson' else stats.spearmanr)(values,df[second])
    st.write('H₀ • '+null)
    st.write(f'Statistic = {result.statistic:.4f} • p = {result.pvalue:.4g}')
    if result.pvalue<alpha:
        st.info('Reject H₀. The sample provides evidence against this null at the selected level.')
    else:
        st.info('Fail to reject H₀. The evidence is insufficient to rule out this null.')
    st.caption('Exploratory only. Related dates and hours weaken independence. Repeated tests increase false positives. Association cannot establish cause.')
