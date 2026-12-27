import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load():
    return [pd.read_parquet(f'app_data/{t}.parquet') for t in ('orders','store_nights','assignment')]
o, sn, a = load()
sn = sn.assign(night=pd.to_datetime(sn.night))
st.title('Zippto Night Owl: do nights pay?')
cities = st.sidebar.multiselect('City', sorted(o.city.unique()), sorted(o.city.unique()))
start, end = o.ts.min().date(), o.ts.max().date()
dates = st.sidebar.date_input('Dates', (pd.Timestamp('2026-09-28').date(), end), start, end)
periods = st.sidebar.multiselect('Period', ['night','day'], ['night','day'])
if len(dates) != 2 or not cities or not periods:
    st.info('Pick a city, a period and a date range.'); st.stop()
d0, d1 = map(pd.Timestamp, dates)
f = o[o.city.isin(cities) & o.period.isin(periods) & (o.ts >= d0) & (o.ts < d1 + pd.Timedelta(days=1))]
s = sn[sn.city.isin(cities) & sn.night.between(d0, d1)]
if f.empty:
    st.info('No orders for this selection.'); st.stop()
def summary(x, stores):
    cm = (x.net_revenue - x.rider_cost - x.packaging).sum() - stores
    return {'Orders': len(x), 'Net GMV': round((x.gmv - x.refund).sum()), 'AOV': round(x.gmv.mean(), 2),
            'On-time %': round(100*x.on_time.mean(), 2), 'Refund %': round(100*x.refund.sum()/x.gmv.sum(), 2),
            'CM per order': round(cm/len(x), 2)}
st.subheader('Night vs day')
st.dataframe(pd.DataFrame({p: summary(x, s.store_cost.sum() if p == 'night' else 0) for p, x in f.groupby('period')}).T)
n = f[f.period == 'night']
if len(n):
    st.subheader('Night margin per order by city (Rs)')
    st.bar_chart(pd.Series({c: summary(x, s[s.city == c].store_cost.sum())['CM per order'] for c, x in n.groupby('city')}))
    st.subheader('Night orders per store-night (about 37 needed at a Rs 25 fee)')
    if len(s):
        st.bar_chart(n[n.ts >= '2026-09-28'].groupby('city').size() / s.groupby('city').size())
st.subheader('Orders per week')
st.line_chart(f.groupby([f.ts.dt.to_period('W').dt.start_time, 'period']).size().unstack())
st.subheader('Free-delivery experiment (since launch; city filter applies, date filter does not)')
m = o[o.since_launch & (o.period == 'night')].copy()
m['cm'] = m.net_revenue - m.rider_cost - m.packaging
u = a.set_index('customer_id').join(m.groupby('customer_id').agg(orders=('cm','size'), cm=('cm','sum')))
u = u[u.city.isin(cities)].fillna({'orders': 0, 'cm': 0})
st.dataframe(u.groupby('experiment_group').agg(users=('orders','size'), night_orders_per_user=('orders','mean'),
    night_margin_per_user_before_store_cost=('cm','mean')))
