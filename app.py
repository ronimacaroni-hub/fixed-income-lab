from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from bonds import analytics, solve_ytm

ROOT = Path(__file__).parent
st.set_page_config(page_title='Fixed Income Lab', page_icon='📈', layout='wide')
st.title('Fixed Income Lab')
st.caption('Bond valuation • Duration & convexity • Portfolio stress tests • Historical Treasury curves')
st.info('Educational model: hypothetical fixed-rate bullet bonds, valued on a coupon date. '
        'Historical U.S. Treasury par curves are shown separately; they are not spot discount rates.')

@st.cache_data
def load_curve():
    return pd.read_csv(ROOT / 'data/treasury_2024.csv', parse_dates=['Date'])

with st.sidebar:
    st.header('Hypothetical bond')
    face = st.number_input('Face value (currency units)', 100.0, 10000000.0, 1000.0, 100.0)
    coupon = st.number_input('Annual coupon (%)', 0.0, 25.0, 6.0, .25) / 100
    frequency = st.selectbox('Coupon payments per year', [1, 2, 4], index=1)
    periods = st.number_input('Remaining coupon periods', 1, 120, 10)
    years = periods / frequency
    st.caption(f'Maturity: {years:g} years')
    ytm = st.number_input('Annual nominal YTM (%)', -5.0, 30.0, 7.0, .25) / 100
    shock = st.slider('Yield shock (basis points)', -300, 300, 100, 25)

a = analytics(face, coupon, years, ytm, frequency)
tabs = st.tabs(['Bond pricing', 'Rate risk', 'Portfolio', 'Treasury curves', 'Methodology'])
with tabs[0]:
    cols = st.columns(4)
    for col, label, value in zip(cols, ['Model price', 'Price / par', 'Macaulay duration', 'Modified duration'],
                                 [f"{a['price']:,.2f}", f"{a['price']/face*100:.2f}%",
                                  f"{a['macaulay']:.3f} years", f"{a['modified']:.3f}"]):
        col.metric(label, value)
    st.caption('Clean price = dirty price here because accrued interest is zero on the assumed coupon date.')
    cash = pd.DataFrame(a['cashflows'])
    st.plotly_chart(px.bar(cash, x='Years', y='Cash flow', title='Contractual cash flows'), use_container_width=True)
    st.dataframe(cash, hide_index=True, use_container_width=True)
    st.download_button('Download cash flows', cash.to_csv(index=False), 'cashflows.csv', 'text/csv')
    market = st.number_input('Hypothetical observed price: solve its YTM', min_value=.01, value=950.0)
    try:
        st.metric('Implied nominal annual YTM', f'{solve_ytm(market,face,coupon,years,frequency)*100:.4f}%')
    except ValueError as exc:
        st.warning(str(exc))

with tabs[1]:
    dy = shock / 10000
    exact = analytics(face, coupon, years, ytm + dy, frequency)['price']
    approx = a['price'] * (1 - a['modified'] * dy + .5 * a['convexity'] * dy**2)
    c = st.columns(4)
    c[0].metric('DV01: approximate value loss for +1 bp', f"{a['dv01']:,.4f}")
    c[1].metric('Convexity (years²)', f"{a['convexity']:.3f}")
    c[2].metric('Exact shocked price', f'{exact:,.2f}', f"{exact-a['price']:+,.2f}")
    c[3].metric('Duration + convexity price', f'{approx:,.2f}')
    rows = []
    for bp in range(-300, 301, 25):
        delta = bp / 10000
        rows.append({'Shock (bp)': bp, 'Exact repricing': analytics(face,coupon,years,ytm+delta,frequency)['price'],
                     'Duration only': a['price']*(1-a['modified']*delta),
                     'Duration + convexity': a['price']*(1-a['modified']*delta+.5*a['convexity']*delta**2)})
    scenarios = pd.DataFrame(rows)
    st.plotly_chart(px.line(scenarios, x='Shock (bp)', y=['Exact repricing','Duration only','Duration + convexity'],
                           title='Nonlinear price response to yield changes'), use_container_width=True)
    st.caption('All changes are absolute changes in annual nominal YTM; 100 bp = 1 percentage point.')
    st.download_button('Download stress scenarios', scenarios.to_csv(index=False), 'scenarios.csv', 'text/csv')

with tabs[2]:
    st.subheader('Hypothetical three-bond portfolio')
    st.caption('Illustrative positions and assumed yields, not actual securities or market quotes. Same currency; long-only.')
    portfolio = pd.read_csv(ROOT / 'data/hypothetical_portfolio.csv')
    st.dataframe(portfolio, hide_index=True, use_container_width=True)
    results = []
    for row in portfolio.to_dict('records'):
        r = analytics(row['Face'],row['CouponPct']/100,row['Years'],row['YieldPct']/100,int(row['Frequency']))
        shifted = analytics(row['Face'],row['CouponPct']/100,row['Years'],row['YieldPct']/100+shock/10000,int(row['Frequency']))
        results.append({'Bond':row['Bond'], 'Market value':row['Units']*r['price'],
                        'Modified duration':r['modified'], 'Convexity':r['convexity'],
                        'DV01':row['Units']*r['dv01'], 'Shocked value':row['Units']*shifted['price']})
    p = pd.DataFrame(results)
    total = p['Market value'].sum()
    c = st.columns(4)
    c[0].metric('Portfolio value', f'{total:,.2f}')
    c[1].metric('Value-weighted modified duration', f"{(p['Market value']*p['Modified duration']).sum()/total:.3f}")
    c[2].metric('Aggregate DV01', f"{p['DV01'].sum():,.2f}")
    c[3].metric(f'P&L at {shock:+d} bp', f"{(p['Shocked value'].sum()-total):+,.2f}")
    st.dataframe(p, hide_index=True, use_container_width=True)
    st.plotly_chart(px.bar(p, x='Bond', y='DV01', title='Contribution to portfolio rate sensitivity'), use_container_width=True)

with tabs[3]:
    data = load_curve()
    dates = sorted(data['Date'].dt.strftime('%Y-%m-%d').unique())
    selected = st.selectbox('Historical observation date', dates, index=len(dates)-1)
    compare = st.selectbox('Compare with', ['None']+dates, index=1)
    wanted = [selected] + ([] if compare == 'None' else [compare])
    curves = data[data['Date'].dt.strftime('%Y-%m-%d').isin(wanted)].copy()
    curves['Observation date'] = curves['Date'].dt.strftime('%Y-%m-%d')
    st.plotly_chart(px.line(curves.sort_values('MaturityYears'), x='MaturityYears', y='YieldPct',
                           color='Observation date', markers=True, labels={'MaturityYears':'Maturity (years)','YieldPct':'Par yield (%)'},
                           title='Official U.S. Treasury par yield curves — 2024 snapshot'), use_container_width=True)
    st.caption(f"Bundled historical data: {dates[0]} to {dates[-1]}. Not live data. No interpolation or missing-rate filling.")
    tenor = st.selectbox('Historical tenor', sorted(data['MaturityYears'].unique()), index=10)
    st.plotly_chart(px.line(data[data['MaturityYears']==tenor].sort_values('Date'),x='Date',y='YieldPct',
                           title=f'{tenor:g}-year par yield history'), use_container_width=True)
    st.download_button('Download entire historical dataset', data.to_csv(index=False), 'treasury_2024.csv','text/csv')
    st.markdown('[Official Treasury data](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2024)')

with tabs[4]:
    st.markdown('''
**Scope:** fixed-rate, noncallable bullet bonds with regular coupons, no default, fees, taxes or optionality.
Settlement is on a coupon date immediately after payment. There are no stub periods or accrued interest.

For face value F, annual coupon c, frequency m, annual nominal yield y and N remaining periods:

- Cash flow: F × c/m each period, plus F at maturity.
- Price: Σ CFₖ / (1 + y/m)ᵏ.
- Macaulay duration: Σ (k/m) × PV(CFₖ) / Price.
- Modified duration: Macaulay duration / (1 + y/m).
- Convexity: Σ k(k+1) × PV(CFₖ) / [Price × m² × (1+y/m)²].
- DV01: Price × modified duration × 0.0001, quoted as a positive sensitivity magnitude.
- Approximate proportional price change: −Dmod × Δy + ½ × convexity × Δy².
- YTM is solved by bisection within −50% to 100% nominal annual yield.

Portfolio shocks move each assumed YTM by the same number of basis points, holding contractual cash flows fixed.
This does not model curve twists, credit-spread changes, reinvestment outcomes or realized holding-period returns.

**Market-data distinction:** the Treasury observations are par yields, not spot rates or executable bond quotes.
They are displayed for historical analysis and are not used to discount the hypothetical bonds.
This project uses U.S. government data, not Indian G-sec data. Currency amounts in the calculators are generic units.
''')
