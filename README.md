# Global CO2 Emissions: Who Emits, How It Changed, and Who Has Decoupled

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![pandas](https://img.shields.io/badge/pandas-analysis-150458)
![matplotlib](https://img.shields.io/badge/matplotlib-visualisation-11557c)

This is a data analysis of **275 years of CO2 emissions** for more than 200 countries, using Our World in Data's dataset, which is built on the Global Carbon Project. It asks the questions behind most climate-policy debates, and every number on this page comes straight from the code.

## Questions

1. How have world emissions grown, and from which fuels?
2. Who are the largest emitters, and how do they compare per person?
3. Who is responsible for the CO2 already in the atmosphere, compared with today's emissions?
4. Can an economy grow while cutting emissions? Which countries have done it?

## Key findings

- World fossil CO2 in 2025: **39.0 billion tonnes**, 71% more than in 1990 and a record high. The 2025 figure is the Global Carbon Project's preliminary estimate.
- **Coal** is still the largest source (40% of 2025 emissions), ahead of oil (33%) and gas (21%).
- **China** emits 32% of the world total, more than the US (13%) and the EU-27 (6%) combined. Per person, though, China's 8.8 t is still below the US figure of 14.5 t.
- **India** is the third-largest emitter (8%), yet emits only 2.2 t per person, under half the world average of 4.7 t.
- **Historical responsibility differs from current emissions.** The US accounts for 23% of all CO2 emitted since 1750, the largest share of any country. The UK and Germany each emit under 2% today but carry 4-5% of the historical total.
- **Decoupling is real but rare.** Between 2005 and 2022, only **17 of 91** countries with more than 10 million people grew their economy while cutting CO2. Those 17 include the UK (CO2 down 46%, GDP up 21%), Spain, Italy and Portugal. The full table is in [`reports/decoupling.csv`](reports/decoupling.csv).

![World emissions by source](reports/figures/world_by_source.png)
![Major emitters](reports/figures/major_emitters.png)
![Per-capita emissions](reports/figures/per_capita_top10.png)
![Historical vs current share](reports/figures/historical_vs_current.png)
![Decoupling](reports/figures/decoupling.png)

## Method notes

- **Countries and aggregates kept apart.** The dataset mixes countries with regions and income groups. Only rows with a real 3-letter ISO code count as countries, so continents and groups are never double counted.
- **Scale shown honestly.** Every chart uses a single y-axis. GDP and CO2 are compared by indexing both to 2005 = 100 rather than plotting them on two different scales.
- **Decoupling defined explicitly:** a country counts as decoupled if real GDP rose and territorial CO2 fell between 2005 and the latest year with GDP data (2022). Countries under 10 million people are excluded, to avoid noise from very small economies.
- **No hard-coded claims.** Statements such as "a record high" or "more than the US and EU combined" are tested in code each time the analysis runs, so they stay true when the data is updated.
- **Limitation:** these are *territorial* emissions, counted where goods are produced. Part of the fall in rich countries reflects manufacturing that moved abroad. Comparing with OWID's `consumption_co2` column would be the natural next step.

## Reproduce

```bash
git clone https://github.com/ajityadav99/co2-emissions-analysis.git
cd co2-emissions-analysis
pip install -r requirements.txt
python -m src.analysis        # downloads the data (about 15 MB) on first run, then writes reports/
```

## Project structure

```
├── src/download_data.py   download, plus checks on file size and columns
├── src/analysis.py        all analysis and charts
├── reports/
│   ├── figures/           charts used above
│   ├── decoupling.csv     GDP vs CO2 change per country, 2005-2022
│   └── summary.md         auto-generated findings
└── data/raw/              downloaded CSV (git-ignored)
```

## Data source

Our World in Data, *CO2 and Greenhouse Gas Emissions* dataset (github.com/owid/co2-data), licensed CC BY 4.0. It draws on the Global Carbon Project, the Energy Institute and the Maddison Project for GDP.

## License

MIT
