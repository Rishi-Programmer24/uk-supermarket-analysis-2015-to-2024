# UK supermarket analysis, 2015 to 2024

This project analyses UK supermarket market share data from 2015 to 2024 and visualises how market concentration changed over time.

## What the project does

- Loads annual market share data from `data/market_share.csv`
- Calculates the four-firm concentration ratio (CR4)
- Calculates the Herfindahl-Hirschman Index (HHI)
- Tracks the combined growth of Aldi and Lidl
- Saves a multi-panel chart to `output/concentration_analysis.png`

## Files

- `analysis.py` contains the full analysis and chart generation
- `data/market_share.csv` contains the input dataset
- `output/concentration_analysis.png` is the generated figure

## How to run

```bash
python3 analysis.py
```

## Key 2024 result

The script classifies the UK supermarket market as moderately concentrated in 2024, with discount retailers continuing to gain share versus the traditional big four.
