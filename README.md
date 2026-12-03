# Nigeria CO2 Emissions by Sector, 2010–2023

An analysis of Nigeria's CO2 emissions by sector (Mt CO2e) using World Bank World Development Indicators data. It shows which sectors drive cumulative emissions and how the national total and each sector have moved over time.

## Key findings

- **Transport** is the largest source: **40.66%** of cumulative emissions over 2010–2023 (677 Mt CO2e).
- **Fugitive emissions** (oil and gas, energy sector) are second at **24.62%**, and the **power industry** is third at **10.86%**.
- Together these three sectors account for about 76% of cumulative emissions.
- National total emissions rose from 94.7 Mt CO2e in 2010 to 127.9 Mt CO2e in 2023 (+35%), a linear trend of about +2.3 Mt CO2e per year. Most of the increase came before 2019; the total has been roughly flat at 122–131 Mt since then.
- The mix is shifting: transport emissions roughly doubled (29.7 to 57.9 Mt) while fugitive emissions fell by almost half (38.8 to 21.3 Mt).

![Sector trends](outputs/sector_trends.png)

Write-up with charts: TODO – paste your LinkedIn post URL

## Data

- Source: World Bank, World Development Indicators (WDI), Nigeria, series `EN.GHG.CO2.*.MT.CE.AR5`, "Carbon dioxide (CO2) emissions from [sector] (Mt CO2e)". Database last updated 10 July 2025.
- Underlying data: EDGAR Community GHG Database, Joint Research Centre (European Commission), published 2024. Emissions are expressed in CO2 equivalent using IPCC AR5 global warming potentials.
- Licence: CC BY-4.0 (attribution required). The raw download is included in `data/raw/`.
- Coverage used: 2010–2023, seven sectors with data.

Data gaps found by the script:

- **2024** is empty in the download, so the analysis ends in 2023.
- **Waste** has no values for any year and is excluded.

## Method

1. Read the WDI download (`data/raw/`), reshape to one row per sector and year, and save it as `data/processed/nigeria_co2_by_sector_long.csv`.
2. Check for empty years and sectors, duplicate rows, negative values and an uneven number of sectors per year.
3. Sum emissions by sector over all years and calculate each sector's share of the cumulative total.
4. Calculate national annual totals and fit a linear trend (least squares) to describe the direction of change.
5. Produce trend, sector-line, bar and pie charts and save the summary tables.

## How to run

```bash
git clone https://github.com/<your-username>/nigeria-co2-emissions-analysis.git
cd nigeria-co2-emissions-analysis
pip install -r requirements.txt
python analysis.py
```

Outputs are written to `outputs/`:

- `sector_shares.csv` – cumulative emissions and share by sector
- `annual_totals.csv` – national annual totals
- `emissions_trend.png`, `sector_trends.png`, `sector_share_bar.png`, `sector_share_pie.png`

## Repository structure

```
.
├── README.md
├── LICENSE
├── requirements.txt
├── analysis.py
├── data/
│   ├── raw/world_bank_wdi_nigeria_co2_by_sector.csv
│   └── processed/nigeria_co2_by_sector_long.csv
└── outputs/
```

## Limitations

- These are modelled estimates, not direct measurements. The WDI metadata states that country-level accuracy for fossil fuel and industrial process emissions ranges roughly from 4% to 35%, and is lower for non-combustion sources.
- Sector shares are cumulative over 2010–2023; individual years can differ.
- The trend line is descriptive, not a forecast.
- Some sector series change sharply between years (for example, building emissions fall from 6.9 Mt in 2015 to 2.5 Mt in 2016), which may reflect changes in the source estimates rather than real change. I have not adjusted for this.

## Author

Monday Akor – energy data analyst, Replenish Energy Limited, Nigeria
LinkedIn: www.linkedin.com/in/monday-akor-a9a98615a

## Licence

Code is released under the MIT Licence (see `LICENSE`). The data is CC BY-4.0, attributed above.
