# Used Car Depreciation Study

How fast do used cars lose value with **age** and **mileage**, and **which brands hold their value best**?
This project analyses 4,009 used-car listings (`data/used_cars.csv`) and estimates depreciation for 30 brands.

![Brand ranking](charts/03_brand_retention_ranking.png)

## Key findings

1. **A typical car keeps about 50% of its value after 5 years and 60,000 miles.** Across all brands, each extra year of age costs about **5%** of value (mileage held fixed), and each extra 10,000 miles costs about **7%** (age held fixed).
2. **The steepest drop is early.** Median listing price falls from about **$86k** for current-model-year cars to **$69k** at 1 year old and **$45k** at 3 years, then flattens out (about **$20k** at 10 years).
3. **Trucks, Tesla and Japanese mainstream brands hold value best.** RAM (~71% kept after 5 yrs / 60k mi), Tesla (~68%), Honda (~61%) and Toyota (~61%) top the ranking.
4. **Luxury and performance brands depreciate fastest.** Maserati (~32%), Land Rover (~39%), Porsche (~41%), Bentley, Mercedes-Benz, Lincoln and BMW (~44-45%) sit at the bottom.
5. **Brands lose value in different ways** (chart 5):
   - *Mileage-sensitive:* Porsche, Maserati, Audi and BMW lose 9-12% per 10k miles, but relatively little per year of age. A low-mileage older Porsche keeps its value well; a high-mileage one doesn't.
   - *Age-sensitive:* Cadillac, GMC, Land Rover, Hyundai and Kia lose 9-11% per year but are less sensitive to miles.
   - *Resilient on both:* RAM, Tesla and Toyota lose under 2.5% per 10k miles.
6. **An accident report costs about 9%** of value compared with an otherwise similar car (same age, mileage and brand). The raw median gap ($21.5k vs $36k) is much bigger because accident cars also tend to be older and higher-mileage.

| Rank | Brand | Listings | Value kept / year | Value kept / 10k mi | Value kept after 5 yrs + 60k mi (95% CI) |
|---:|---|---:|---:|---:|---|
| 1 | RAM | 91 | 94.7% | 98.7% | **71%** (62%-80%) |
| 2 | Tesla | 87 | 95.1% | 97.8% | **68%** (61%-76%) |
| 3 | Honda | 62 | 98.2% | 93.4% | **61%** (51%-69%) |
| 4 | Toyota | 192 | 92.0% | 98.6% | **61%** (57%-65%) |
| 5 | Ford | 378 | 95.2% | 94.5% | **56%** (52%-60%) |
| 6 | Jeep | 138 | 95.7% | 93.9% | **55%** (51%-59%) |
| 7 | INFINITI | 59 | 94.2% | 95.0% | **55%** (50%-61%) |
| 8 | Subaru | 64 | 97.3% | 92.5% | **55%** (50%-61%) |
| 9 | Acura | 61 | 94.9% | 94.3% | **54%** (51%-59%) |
| 10 | Chevrolet | 282 | 94.7% | 94.3% | **54%** (50%-57%) |
| 11 | Dodge | 89 | 96.0% | 93.0% | **53%** (44%-60%) |
| 12 | GMC | 90 | 89.6% | 98.4% | **52%** (46%-57%) |
| 13 | Volkswagen | 59 | 95.9% | 92.7% | **51%** (44%-58%) |
| 14 | Mazda | 60 | 94.7% | 93.6% | **51%** (46%-55%) |
| 15 | Lexus | 160 | 94.1% | 93.8% | **50%** (47%-54%) |
| 16 | Hyundai | 72 | 91.0% | 96.4% | **50%** (45%-56%) |
| 17 | MINI | 33 | 92.0% | 95.2% | **49%** (43%-56%) |
| 18 | Kia | 76 | 91.0% | 95.6% | **47%** (44%-52%) |
| 19 | Volvo | 37 | 91.1% | 95.5% | **47%** (43%-51%) |
| 20 | Audi | 200 | 96.6% | 90.7% | **47%** (43%-51%) |
| 21 | Nissan | 113 | 95.5% | 91.2% | **46%** (40%-51%) |
| 22 | Cadillac | 104 | 89.3% | 96.4% | **46%** (40%-52%) |
| 23 | Jaguar | 44 | 95.6% | 90.8% | **45%** (32%-59%) |
| 24 | BMW | 373 | 95.5% | 90.9% | **45%** (41%-48%) |
| 25 | Lincoln | 52 | 91.7% | 93.9% | **45%** (37%-53%) |
| 26 | Mercedes-Benz | 313 | 91.4% | 94.0% | **44%** (38%-49%) |
| 27 | Bentley | 33 | 91.9% | 93.0% | **43%** (36%-50%) |
| 28 | Porsche | 195 | 97.5% | 88.2% | **41%** (35%-49%) |
| 29 | Land Rover | 129 | 89.8% | 93.4% | **39%** (35%-42%) |
| 30 | Maserati | 33 | 92.3% | 88.5% | **32%** (23%-45%) |

Full table: [`results/brand_depreciation.csv`](results/brand_depreciation.csv).

## Charts

| | |
|---|---|
| ![Price by age](charts/01_price_by_age.png) | ![Price vs mileage](charts/02_price_vs_mileage.png) |
| ![Value curves](charts/04_brand_value_curves.png) | ![Age vs mileage](charts/05_age_vs_mileage_by_brand.png) |
| ![Accident history](charts/06_accident_history.png) | |

## Data

- `data/used_cars.csv` is the **original dataset, unmodified**.
- `data/newcar.csv` is a **filtered copy** used for the analysis. It only *drops* rows and columns; every remaining value is byte-for-byte identical to the original (the build script asserts this). Nothing is parsed, rounded or renamed in either file.
  - Columns dropped: `engine`, `transmission`, `ext_col`, `int_col` (not needed for depreciation).
  - Rows dropped: model year before 2000 (67 classics/collectibles, which often *appreciate*), price above $500,000 (8 hypercar outliers), and brands with fewer than 30 remaining listings (too few for a reliable estimate).
  - Result: 3,679 listings, 30 brands, 8 columns.
- Text fields like `"$10,300"` and `"51,000 mi."` are converted to numbers **in memory only** inside `src/analyze.py`.
- The source data truncates some brand names (`Land` = Land Rover). The data keeps the original value; charts and this README just show the full name.

## Method

The data has no original sticker price, so depreciation is estimated **cross-sectionally**: comparing listings of different ages and mileages at the same point in time. Age is `2024 - model_year` (2024 is the newest model year in the data). For each brand:

```
log(price) = a + b*age + c*(miles / 10,000) + d*accident_reported + e*no_clean_title
```

- `exp(b)` = share of value kept per extra year (mileage fixed)
- `exp(c)` = share of value kept per extra 10,000 miles (age fixed)
- `exp(5b + 6c)` = share of value kept after a typical 5 years at 12,000 miles/year

95% confidence intervals come from 1,000 bootstrap resamples per brand.

### Caveats

- **Cross-sectional, not true resale tracking.** A brand's line-up changes over time (e.g. Tesla's older listings are mostly pricier Model S/X, newer ones more Model 3/Y; recent new-car price cuts are not separated out).
- **Model mix matters.** Brands are compared as they appear in this sample, not model-for-model. RAM's strong result reflects pickup trucks generally.
- **Listing prices, not sale prices.**
- Smaller brands (n around 30-60) have wide intervals; overlapping intervals mean the ranking between them is not certain.

## Reproduce

```bash
pip install -r requirements.txt
python src/make_newcar.py   # builds data/newcar.csv from data/used_cars.csv
python src/analyze.py       # writes charts/ and results/
```
