import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title='Zippto Night Owl Dashboard', layout='wide')

st.markdown("""
<style>
.stApp {background-color: #F7F8FA;}
.block-container {max-width: 1500px; padding-top: 1.2rem; padding-bottom: 2rem;}
.header {background: linear-gradient(90deg, #0F2040, #173A6B); color: white;
         padding: 26px 30px; border-radius: 18px; margin-bottom: 18px;}
.header h1 {color: white; margin: 0; font-size: 34px;}
.header p {color: #D7E3F5; margin: 6px 0 0 0; font-size: 15px;}
.kpi {background: white; border-radius: 14px; padding: 18px;
      box-shadow: 0 2px 10px rgba(15, 32, 64, 0.08); min-height: 112px;}
.kpi-label {color: #667085; font-size: 11px; font-weight: 700;
            letter-spacing: 0.08em; text-transform: uppercase;}
.kpi-value {color: #0F2040; font-size: 28px; font-weight: 800; margin: 6px 0 2px 0;}
.kpi-sub {color: #667085; font-size: 12px;}
.insight {background: white; border-left: 6px solid #0E9F8A; border-radius: 14px;
          padding: 20px 24px; box-shadow: 0 2px 10px rgba(15, 32, 64, 0.08);
          color: #1A2333; font-size: 16px; line-height: 1.6;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header">
  <h1>Zippto Night Owl: Does midnight delivery pay?</h1>
  <p>28 Sep to 22 Nov 2026 | Night = 00:00 to 04:00 IST | Delivered orders only</p>
</div>
""", unsafe_allow_html=True)

BASE = Path(__file__).parent
DATA = BASE / 'data'
required_files = [DATA / 'dashboard_cube.csv', DATA / 'lift_by_week.csv', DATA / 'repeat_by_city.csv']
missing_files = [str(f) for f in required_files if not f.exists()]
if missing_files:
    st.error('Data file missing. Please check the data folder.')
    st.write(missing_files)
    st.stop()

cube = pd.read_csv(DATA / 'dashboard_cube.csv')
lift = pd.read_csv(DATA / 'lift_by_week.csv')
repeat = pd.read_csv(DATA / 'repeat_by_city.csv')

cube['day_night'] = cube.band.apply(lambda x: 'Night' if x == '00-04 night' else 'Day')
cube['experiment_label'] = cube.experiment_group.map(
    {'free_delivery': 'Free delivery', 'control': 'Control'}
).fillna(cube.experiment_group)

band_order = ['00-04 night', '06-10', '10-16', '16-22', '22-24']
city_options = sorted(cube.city_clean.unique())
band_options = [b for b in band_order if b in cube.band.unique()]
exp_options = ['Control', 'Free delivery']

f1, f2, f3, f4 = st.columns(4)
selected_cities = f1.multiselect('City', city_options, default=city_options)
selected_bands = f2.multiselect('Hour band', band_options, default=band_options)
week_range = f3.slider('Week', 1, 16, (9, 16))
selected_exp = f4.multiselect('Experiment group', exp_options, default=exp_options)

if not selected_cities or not selected_bands or not selected_exp:
    st.warning('Please select at least one value in every filter.')
    st.stop()

filtered = cube[
    cube.city_clean.isin(selected_cities) &
    cube.band.isin(selected_bands) &
    cube.week_all.between(week_range[0], week_range[1]) &
    cube.experiment_label.isin(selected_exp)
].copy()

orders = filtered.orders.sum()
gmv = filtered.gmv.sum()
aov = gmv / orders if orders else 0
margin = filtered.margin_total.sum() / orders if orders else 0
ontime = filtered.ontime_orders.sum() / orders * 100 if orders else 0

repeat_selected = repeat[repeat.city.isin(selected_cities)]
repeat_rate = (
    (repeat_selected.repeat_rate_pct * repeat_selected.night_customers).sum()
    / repeat_selected.night_customers.sum()
)

def money_compact(x):
    if abs(x) >= 10000000:
        return f'₹{x / 10000000:.2f} Cr'
    if abs(x) >= 100000:
        return f'₹{x / 100000:.2f} Lakh'
    return f'₹{x:,.0f}'

margin_colour = '#D64545' if margin < 0 else '#0E9F8A'
kpis = [
    ('Orders', f'{orders:,.0f}', 'Delivered orders', '#0F2040'),
    ('GMV', money_compact(gmv), 'Gross merchandise value', '#0F2040'),
    ('AOV', f'₹{aov:,.2f}', 'Per selected order', '#0F2040'),
    ('Margin per order', f'₹{margin:,.2f}', 'After night store cost', margin_colour),
    ('Repeat rate', f'{repeat_rate:.2f}%', 'Night customers', '#0F2040'),
    ('On-time %', f'{ontime:.2f}%', 'Within promised time', '#0E9F8A'),
]

cols = st.columns(6)
for col, (label, value, sub, colour) in zip(cols, kpis):
    col.markdown(f"""
    <div class="kpi">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value" style="color:{colour}">{value}</div>
      <div class="kpi-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

st.write('')

def style_fig(fig, title):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#0F2040')),
        template='plotly_white', height=390,
        margin=dict(l=20, r=20, t=65, b=20),
        legend_title_text='', paper_bgcolor='white', plot_bgcolor='white',
        font=dict(family='Arial', color='#1A2333')
    )
    return fig

left, right = st.columns(2)
weekly = cube[
    cube.city_clean.isin(selected_cities) &
    cube.experiment_label.isin(selected_exp)
].groupby(['week_all', 'day_night'], as_index=False).orders.sum()

fig1 = px.bar(
    weekly, x='week_all', y='orders', color='day_night', barmode='stack',
    color_discrete_map={'Night': '#0F2040', 'Day': '#0E9F8A'},
    labels={'week_all': 'Week', 'orders': 'Delivered orders'}
)
left.plotly_chart(style_fig(fig1, 'Day orders stayed flat after launch, night orders are extra'), use_container_width=True)
left.caption('This chart shows all 16 weeks. It follows City and Experiment filters.')

night_city = cube[
    (cube.band == '00-04 night') &
    (cube.week_all >= 9) &
    cube.city_clean.isin(selected_cities) &
    cube.experiment_label.isin(selected_exp)
].groupby('city_clean', as_index=False).agg(orders=('orders', 'sum'), margin_total=('margin_total', 'sum'))
night_city['margin_per_order'] = night_city.margin_total / night_city.orders
night_city = night_city.sort_values('margin_per_order', ascending=False)

fig2 = px.bar(
    night_city, x='margin_per_order', y='city_clean', orientation='h',
    text='margin_per_order', color_discrete_sequence=['#D64545'],
    labels={'margin_per_order': 'Margin per night order (₹)', 'city_clean': 'City'}
)
fig2.update_traces(texttemplate='₹%{text:.2f}', textposition='outside')
fig2.add_vline(x=0, line_color='#0F2040', line_width=2)
fig2 = style_fig(fig2, 'Every city loses money at night, Hyderabad most')
fig2.update_layout(margin=dict(l=20, r=80, t=65, b=20))
fig2.update_xaxes(range=[night_city.margin_per_order.min() * 1.35, 8])
right.plotly_chart(fig2, use_container_width=True)
right.caption('Night only, since launch. Keep both experiment groups selected for headline values.')

left2, right2 = st.columns(2)
band_df = cube[
    (cube.week_all >= 9) &
    cube.city_clean.isin(selected_cities) &
    cube.experiment_label.isin(selected_exp)
].groupby('band', as_index=False).orders.sum()
band_df['band'] = pd.Categorical(band_df.band, categories=band_order, ordered=True)
band_df = band_df.sort_values('band')

fig3 = px.bar(
    band_df, x='band', y='orders', color='band',
    color_discrete_map={
        '00-04 night': '#0F2040', '06-10': '#0E9F8A', '10-16': '#7FB3D5',
        '16-22': '#2E86AB', '22-24': '#F2A93B'
    },
    labels={'band': 'Hour band', 'orders': 'Delivered orders'}
)
fig3.update_layout(showlegend=False)
left2.plotly_chart(style_fig(fig3, 'Night is 16.89% of orders since launch'), use_container_width=True)
left2.caption('Since launch only. It follows City and Experiment filters.')

fig4 = px.bar(
    lift, x='week', y='lift_pct', text='lift_pct',
    color_discrete_sequence=['#F2A93B'],
    labels={'week': 'Week since launch', 'lift_pct': 'Lift %'}
)
fig4.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
fig4 = style_fig(fig4, 'Free delivery lift fell from +36.6% to about 0%')
fig4.update_yaxes(range=[-5, lift.lift_pct.max() * 1.25])
right2.plotly_chart(fig4, use_container_width=True)
right2.caption('Lift in night orders per assigned user, free delivery against control.')

st.markdown("""
<div class="insight">
<b>What this means:</b> Night adds orders, not profit. Margin is
<b>₹-21.52 per night order</b> against <b>₹+97.17 in the day</b>.
Bengaluru is near break-even at ₹-1.77, but Hyderabad loses ₹-52.14
per night order. Free delivery lift was +14.85% overall, but about
0% by week 8.
</div>
""", unsafe_allow_html=True)

st.write('')

with st.expander('Drill-down table: city and hour band'):
    drill = filtered.groupby(['city_clean', 'band'], as_index=False).agg(
        orders=('orders', 'sum'), gmv=('gmv', 'sum'),
        margin_total=('margin_total', 'sum'), ontime_orders=('ontime_orders', 'sum')
    )
    drill['aov'] = drill.gmv / drill.orders
    drill['margin_per_order'] = drill.margin_total / drill.orders
    drill['ontime_pct'] = drill.ontime_orders / drill.orders * 100
    st.dataframe(drill.round(2), use_container_width=True, hide_index=True)

st.download_button(
    'Download filtered data',
    filtered.to_csv(index=False),
    'filtered_dashboard_data.csv',
    'text/csv'
)

st.caption(
    'Margin includes product margin, discount, delivery fee, rider cost, '
    'packaging and night store cost. In the cube, night store cost is split '
    'equally between the two experiment groups, so select both groups for '
    'headline margin values. Repeat rate is for night customers since launch.'
)
