# Fixed Income Lab

A Streamlit portfolio project with bond pricing, YTM solving, duration, convexity, DV01, rate-shock analysis, a hypothetical portfolio and official historical U.S. Treasury yield curves.

## Run locally

Use Python 3.11 or 3.12. In this folder:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run app.py
```

## GitHub upload — no command line required

1. Sign in to GitHub and create a new **public** repository named `fixed-income-lab`.
2. Choose **uploading an existing file**, or **Add file → Upload files**.
3. Drag this folder's contents into the upload area. Keep `app.py`, `bonds.py`, and `requirements.txt` at the repository root. Preserve the `data` folder with its CSV, XML and source.json files. Do not upload only the ZIP.
4. Commit the files. Check that `data/treasury_2024.csv` is visible in the repository.

## Deploy and share

1. Open https://share.streamlit.io and sign in/connect GitHub.
2. Click **Create app** and choose the repository and branch (usually `main`).
3. Set the main file to **app.py**. In advanced settings, use Python 3.12 if available.
4. Choose an available app URL and deploy. No API key, secrets or college Power BI permission is required.
5. Ensure the app is public in its sharing settings. Open the resulting `https://YOUR-APP.streamlit.app` link in a private/incognito window.
6. Test the five tabs and change a bond input before adding the link to your CV. The URL above is a placeholder; deployment generates the real address.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Data

`data/treasury_2024.csv` is parsed from the retained official Treasury XML. `data/source.json` records the source URL, coverage and hash. It is a fixed historical 2024 dataset, not a live feed. Recreate the CSV with `python prepare_data.py`. Missing yields are omitted. The illustrative portfolio CSV is explicitly hypothetical, with assumed yields; it does not contain actual security quotes.

Treasury rates are **par yields**. The app displays them separately and never misuses them as spot discount rates. Source: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2024

## Method and limits

Pricing discounts regular coupon and principal payments at a single nominal YTM compounded at coupon frequency. Settlement is on a coupon date immediately after payment: zero accrued interest, clean = dirty price. No stubs, actual-date/day-count conventions, callable bonds, default, taxes or transaction costs. Duration/convexity are analytic derivatives; tests compare them with finite differences. YTM uses bisection over -50% to 100%. DV01 is a positive approximate loss for a 1 bp yield rise. Portfolio rate shocks are parallel changes to each assumed YTM, not a full term-structure valuation. Calculators use generic currency units; Treasury data are U.S., not Indian G-secs.

## Suggested CV bullet — after deployment testing

Built a Python/Streamlit fixed-income analytics app covering bond pricing, YTM, duration, convexity, DV01 and portfolio rate-shock analysis; integrated official historical U.S. Treasury par yield curves and validated analytic sensitivities against numerical repricing.
