"""Interactive explorer for the elite cohort of the cleaned OpenIPF competition dataset."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title='Powerlifting | Athlete Explorer', page_icon='🏋️', layout='wide')
LIFTS = ['Squat', 'Bench', 'Deadlift']
RAW = ['Best3SquatKg', 'Best3BenchKg', 'Best3DeadliftKg']
COLORS = {'Squat':'#16856b','Bench':'#3979ce','Deadlift':'#d46c43','Total':'#7760ae'}
PROFILES = ['Balanced','S+','D-','B+','S-','D+','B-']
ANGLES = np.deg2rad([90,30,-30,-90,-150,150])
PROFILE_COLORS = dict(zip(PROFILES,['#89929e','#16856b','#e6a14a','#3979ce','#bd65a2','#d46c43','#8a78c9']))
THRESHOLD = .20
APP_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = APP_DIR.parent / 'data' / 'processed'
if not (DEFAULT_DATA_DIR / 'elite_history.parquet').exists():
    DEFAULT_DATA_DIR = APP_DIR / 'data' / 'processed'
ROOT = Path(os.environ.get('POWERLIFTING_DATA_DIR', DEFAULT_DATA_DIR))

@st.cache_data(show_spinner='Loading competition records…')
def load_data(path):
    df = pd.read_parquet(path)
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    return df.dropna(subset=['Date','Name','Sex']).sort_values('Date', kind='stable')

def layout(fig, height=400):
    fig.update_layout(height=height, margin=dict(l=20,r=20,t=35,b=20), hovermode='closest', legend=dict(orientation='h',y=1.04,x=0), template='plotly_white')
    return fig

def timeline(df, columns, titles, colors, unit):
    fig = make_subplots(rows=len(columns), cols=1, shared_xaxes=True, vertical_spacing=.09 if len(columns)>1 else .05, subplot_titles=titles)
    for i,(col,title,color) in enumerate(zip(columns,titles,colors),1):
        fig.add_trace(go.Scatter(x=df.Date,y=df[col],mode='lines+markers',name=title,line=dict(color=color,width=2),marker=dict(size=6),customdata=df[['MeetName','MeetNumber']],hovertemplate='%{x|%d %b %Y}<br>%{customdata[0]}<br>Entry %{customdata[1]}<br>%{y:.2f} '+unit+'<extra>%{fullData.name}</extra>'),row=i,col=1)
        fig.update_yaxes(title_text=unit,row=i,col=1)
    fig.update_xaxes(title_text='Competition date',row=len(columns),col=1)
    fig.update_layout(showlegend=False)
    return layout(fig, 245*len(columns)+50)

def raw_trajectory(df):
    fig=go.Figure(go.Scatter3d(x=df[RAW[0]],y=df[RAW[1]],z=df[RAW[2]],mode='lines+markers',line=dict(color='#8393ad',width=4),marker=dict(size=5,color=df.MeetNumber,colorscale='Viridis',showscale=True,colorbar=dict(title='Entry')),customdata=df[['DateLabel','MeetName','MeetNumber']],hovertemplate='Entry %{customdata[2]} · %{customdata[0]}<br>%{customdata[1]}<br>Squat %{x} kg<br>Bench %{y} kg<br>Deadlift %{z} kg<extra></extra>'))
    fig.update_layout(scene=dict(xaxis_title='Squat (kg)',yaxis_title='Bench (kg)',zaxis_title='Deadlift (kg)',aspectmode='data'))
    return layout(fig,500)

def profile_trajectory(df,suffix):
    s,b,d=[df[f'{lift}_Profile_{suffix}'].to_numpy() for lift in LIFTS]
    x=(b-d)/np.sqrt(2); y=(2*s-b-d)/np.sqrt(6)
    r=THRESHOLD*np.sqrt(3)
    limit=max(0.85, float(np.nanmax(np.abs(np.r_[x,y])))*1.28)
    fig=go.Figure()
    for name,angle in zip(PROFILES[1:],ANGLES):
        arc=np.linspace(angle-np.pi/6,angle+np.pi/6,45)
        outer=limit*2
        xx=np.r_[r*np.cos(arc),outer*np.cos(arc[::-1]),r*np.cos(arc[0])]
        yy=np.r_[r*np.sin(arc),outer*np.sin(arc[::-1]),r*np.sin(arc[0])]
        fig.add_trace(go.Scatter(x=xx,y=yy,fill='toself',mode='lines',line=dict(width=0),fillcolor=PROFILE_COLORS[name],opacity=.10,hoverinfo='skip',showlegend=False))
        a=angle+np.pi/6
        fig.add_shape(type='line',x0=r*np.cos(a),y0=r*np.sin(a),x1=outer*np.cos(a),y1=outer*np.sin(a),line=dict(color='#abb3bf',dash='dot',width=1))
        fig.add_annotation(x=.91*limit*np.cos(angle),y=.91*limit*np.sin(angle),text=name,showarrow=False,font=dict(size=15,color=PROFILE_COLORS[name]))
    fig.add_shape(type='circle',x0=-r,y0=-r,x1=r,y1=r,fillcolor='rgba(137,146,158,.18)',line=dict(color='#89929e',dash='dot'))
    fig.add_annotation(x=0,y=0,text='Balanced',showarrow=False,font=dict(size=10,color='#687382'))
    labels=df[f'GeometricProfile_{suffix}'].astype(str)
    custom=np.column_stack([df.DateLabel,df.MeetName,df.MeetNumber,labels,df[f'SII_{suffix}'].round(3)])
    fig.add_trace(go.Scatter(x=x,y=y,mode='lines+markers',name='Career trajectory',line=dict(color='#334155',width=1.5),marker=dict(size=9,color=df.MeetNumber,colorscale='Viridis',showscale=True,colorbar=dict(title='Entry')),customdata=custom,hovertemplate='Entry %{customdata[2]} · %{customdata[0]}<br>%{customdata[1]}<br>Profile %{customdata[3]}<br>SII %{customdata[4]}<extra></extra>'))
    for idx,label in [(0,'First'),(-1,'Latest')]:
        fig.add_trace(go.Scatter(x=[x[idx]],y=[y[idx]],mode='markers+text',text=[label],textposition='top center',name=label,marker=dict(size=13,symbol='diamond' if idx==0 else 'star',color='#d46c43' if idx==0 else '#16856b',line=dict(color='white',width=1)),hoverinfo='skip'))
    fig.update_xaxes(range=[-limit,limit],title='Bench vs. deadlift contrast',zeroline=False)
    fig.update_yaxes(range=[-limit,limit],title='Squat specialization contrast',scaleanchor='x',scaleratio=1,zeroline=False)
    return layout(fig,620)

def main():
    st.title('Powerlifting — Athlete Explorer')
    st.caption('Explore elite competition histories, strength progression and relative specialization.')
    source='Elite athletes — Top 25 per sex and weight class'
    st.sidebar.caption(source)
    data_path=ROOT/'elite_history.parquet'
    if not data_path.exists():
        st.error(f'Missing data file: {data_path}. Set POWERLIFTING_DATA_DIR to the folder containing elite_history.parquet. See README.')
        st.stop()
    df=load_data(str(data_path))
    sex=st.sidebar.selectbox('Sex',['All','M','F'],format_func=lambda x:{'M':'Men','F':'Women','All':'All'}[x])
    if sex!='All': df=df[df.Sex==sex]
    counts=df.groupby(['Name','Sex'],observed=True).size().rename('Entries').reset_index()
    min_entries=st.sidebar.number_input('Minimum competition entries',min_value=1,max_value=100,value=1)
    counts=counts[counts.Entries>=min_entries].sort_values(['Entries','Name'],ascending=[False,True])
    query=st.sidebar.text_input('Search athlete name',placeholder='e.g. Tarinidis')
    if query: counts=counts[counts.Name.str.contains(query,case=False,regex=False,na=False)]
    if counts.empty:
        st.info('No athlete matches your filters.'); st.stop()
    options=list(counts[['Name','Sex']].itertuples(index=False,name=None))
    counts_map=dict(zip(options,counts.Entries))
    default_index = next((i for i, (n, g) in enumerate(options) if n.strip().casefold() == 'tiffany chapon' and g == 'F'), 0)
    name,gender=st.sidebar.selectbox('Athlete',options,index=default_index,format_func=lambda k:f'{k[0]} · {k[1]} · {counts_map[k]} entries')
    suffix=st.sidebar.radio('Normalization',['BWZ','ClassZ'],help='BWZ uses exact bodyweight; ClassZ uses weight-class reference statistics.')
    full=df[(df.Name==name)&(df.Sex==gender)].sort_values('Date',kind='stable').copy()
    full['MeetNumber']=np.arange(1,len(full)+1)
    full['DateLabel']=full.Date.dt.strftime('%Y-%m-%d')
    st.sidebar.caption('Histories are restricted to cleaned raw SBD entries in the project observation window (2011–2026).')
    st.header(name)
    st.caption(f'{"Men" if gender=="M" else "Women"} · {full.Date.iloc[0]:%d %b %Y} – {full.Date.iloc[-1]:%d %b %Y} · {source}')
    first,last=full.iloc[0],full.iloc[-1]
    profile_col=f'GeometricProfile_{suffix}'; sii_col=f'SII_{suffix}'
    a,b,c,d,e=st.columns(5)
    a.metric('Competition entries',len(full)); b.metric('Best competition total',f'{full.CalculatedTotalKg.max():g} kg')
    c.metric('Total change',f'{last.CalculatedTotalKg-first.CalculatedTotalKg:+g} kg'); d.metric('Latest profile',str(last[profile_col])); e.metric('Latest SII',f'{last[sii_col]:.3f}',f'{last[sii_col]-first[sii_col]:+.3f}',delta_color='inverse')
    st.caption('First-to-latest observed change, not necessarily lifetime progression. Best lifts may come from different meets.')
    for col,lift,raw in zip(st.columns(3),LIFTS,RAW): col.metric(f'Best {lift.lower()}',f'{full[raw].max():g} kg')
    if len(full)>1:
        start,end=st.slider('Competition entries to display',1,len(full),(1,len(full)))
        view=full[full.MeetNumber.between(start,end)].copy()
    else: view=full.copy()
    tabs=st.tabs(['Performance progression','Profile trajectory','Competition history'])
    with tabs[0]:
        st.subheader('Competition lifts over time')
        st.plotly_chart(timeline(view,RAW+['CalculatedTotalKg'],LIFTS+['Total'],list(COLORS.values()),'kg'),use_container_width=True)
        st.subheader('Raw strength trajectory in 3D')
        st.plotly_chart(raw_trajectory(view),use_container_width=True)
        st.caption('Each point is a competition entry; connected in chronological order. Best successful competition lifts are not necessarily true physiological 1RMs.')
        st.plotly_chart(timeline(view,['BodyweightKg'],['Bodyweight'],['#64748b'],'kg'),use_container_width=True)
    with tabs[1]:
        st.subheader('Relative strength profile trajectory')
        st.plotly_chart(profile_trajectory(view,suffix),use_container_width=True)
        st.caption('The six sectors are a deterministic geometric taxonomy, not learned clusters. The central region uses SII ≤ 0.20. Distance from zero is √3 × SII; direction indicates relative specialization. Colors along the trajectory indicate chronological entry number.')
        left,right=st.columns(2)
        with left:
            st.subheader('Profile transitions')
            fig=go.Figure(go.Scatter(x=view.Date,y=view[profile_col].astype(str),mode='lines+markers',line=dict(shape='hv',color='#64748b'),marker=dict(size=9,color=[PROFILE_COLORS.get(str(v),'#999999') for v in view[profile_col]]),customdata=view[['MeetName','MeetNumber']],hovertemplate='%{x|%d %b %Y}<br>%{y}<br>%{customdata[0]}<extra></extra>'))
            fig.update_yaxes(categoryorder='array',categoryarray=PROFILES,title='Geometric profile')
            st.plotly_chart(layout(fig,360),use_container_width=True)
            transitions=view[profile_col].astype(str).ne(view[profile_col].astype(str).shift()).sum()-1
            st.metric('Profile changes in selected entries',max(0,int(transitions)))
        with right:
            st.subheader('Strength imbalance over time')
            fig=go.Figure(go.Scatter(x=view.Date,y=view[sii_col],mode='lines+markers',name='SII',line=dict(color='#3979ce')))
            fig.add_hline(y=THRESHOLD,line_dash='dash',annotation_text='Balanced threshold')
            fig.update_yaxes(title='SII',rangemode='tozero')
            st.plotly_chart(layout(fig,360),use_container_width=True)
        st.subheader('Normalized lift performance')
        fig=go.Figure()
        for lift in LIFTS: fig.add_trace(go.Scatter(x=view.Date,y=view[f'{lift}_{suffix}'],mode='lines+markers',name=lift,line=dict(color=COLORS[lift])))
        fig.add_trace(go.Scatter(x=view.Date,y=view[f'Overall_{suffix}'],mode='lines',name='Overall',line=dict(color='#334155',dash='dot')))
        fig.add_hline(y=0,line_dash='dot'); fig.update_yaxes(title='Standardized strength')
        st.plotly_chart(layout(fig,420),use_container_width=True)
        st.caption('These scores reuse the fixed reference models from the research notebook. A profile change can occur near a sector boundary even when continuous strength changes are small.')
    with tabs[2]:
        cols=['MeetNumber','Date','MeetName','Federation','BodyweightKg','StandardizedWeightClass',*RAW,'CalculatedTotalKg',profile_col,sii_col]
        table=view[cols].copy()
        table['Date']=table.Date.dt.strftime('%Y-%m-%d')
        st.dataframe(table,use_container_width=True,hide_index=True)
        st.download_button('Download selected career (CSV)',table.to_csv(index=False).encode(),file_name='athlete_history.csv',mime='text/csv')
    st.divider()
    st.caption('Source: OpenPowerlifting / OpenIPF data, cleaned and normalized in the Advanced Machine Learning research project. Descriptive analysis only; no causal training prescriptions. Athlete identity uses name and sex.')

if __name__=='__main__': main()
