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
