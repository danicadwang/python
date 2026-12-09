# Ottawa Housing Market Data: Sources and Downloads

## 1. Introduction

This document describes the data sources, download procedures, dataset sizes, available indicators, and data quality for my Ottawa Housing Market ISU project. I use two datasets to study historical housing prices and their relationships with economic conditions.

## 2. Data Sources

### 2.1 HomesTrend: Combined Market View

- **Source:** [Ottawa Real Estate Data Explorer](https://www.homestrend.ca/explorer?city=ottawa)
- **CSV filename:** `homestrend-combined-market-view.csv`
- **Date range:** January 2018 to November 2026
- **Monthly records:** 107
- **Economic indicators:** 11

#### How to download

1. Open the Ottawa Real Estate Data Explorer.
2. Select **Ottawa** as the city.
3. Choose **Combined Market View**.
4. Scroll down to **Data Table**.
5. Click **Export CSV**.
6. Save the file as `homestrend-combined-market-view.csv`.

#### Available indicators and data quality

| Economic indicator | Total records | Missing values | Valid values |
| --- | ---: | ---: | ---: |
| Bank of Canada interest rate (%) | 107 | 1 | 106 |
| Five-year mortgage rate (%) | 107 | 0 | 107 |
| Inflation (%) | 107 | 16 | 91 |
| Rental vacancy rate (%) | 107 | 0 | 107 |
| Unemployment rate (%) | 107 | 6 | 101 |
| Population growth (%) | 107 | 0 | 107 |
| Five-year bond yield (%) | 107 | 0 | 107 |
| Consumer confidence (net score) | 107 | 60 | 47 |
| USD/CAD exchange rate | 107 | 0 | 107 |
| WTI oil price (USD per barrel) | 107 | 0 | 107 |
| Immigration (number of people) | 107 | 0 | 107 |
| **Total** | **1,177** | **83** | **1,094** |

The economic dataset has **92.95% data completeness**.

### 2.2 CREA: MLS Home Price Index (HPI)

- **Source:** [Canadian Real Estate Association (CREA) MLS Home Price Index Tool](https://www.crea.ca/housing-market-stats/mls-home-price-index/hpi-tool/)
- **ZIP filename:** `MLS_HPI-Nov-2026.zip`
- **Excel filename:** `Seasonally Adjusted (M).xlsx`
- **Target CSV filename:** `AverageHousePrice_Seasonally_Adjusted.csv`
- **Dataset:** Monthly, seasonally adjusted MLS HPI and benchmark housing prices.
- **Date range:** January 2005 to October 2026
- **Monthly records:** 262
- **Housing indicators:** 12

#### How to download and convert to CSV

1. Open the CREA MLS HPI Tool.
2. Find **Download Data** and download `MLS_HPI-Nov-2026.zip`.
3. Extract the ZIP archive.
4. Open `Seasonally Adjusted (M).xlsx` in Microsoft Excel.
5. Select the worksheet containing the required housing data.
6. Choose **File > Save As**.
7. Select **CSV UTF-8 (Comma delimited) (*.csv)**.
8. Save the file as `AverageHousePrice_Seasonally_Adjusted.csv`.

> CSV files store only one worksheet at a time and do not preserve Excel formatting or formulas. Verify the exported headers, dates, and numerical values.

#### Available indicators and data quality

| Housing category | Indicator | Valid records | Missing values |
| --- | --- | ---: | ---: |
| Apartment | Benchmark Price | 262 | 0 |
| Apartment | HPI | 262 | 0 |
| Composite | Benchmark Price | 262 | 0 |
| Composite | HPI | 262 | 0 |
| One-Storey | Benchmark Price | 262 | 0 |
| One-Storey | HPI | 262 | 0 |
| Single-Family | Benchmark Price | 262 | 0 |
| Single-Family | HPI | 262 | 0 |
| Townhouse | Benchmark Price | 262 | 0 |
| Townhouse | HPI | 262 | 0 |
| Two-Storey | Benchmark Price | 262 | 0 |
| Two-Storey | HPI | 262 | 0 |
| **Total** | | **3,144** | **0** |

The housing dataset has **100% data completeness**. Benchmark prices represent typical homes and are not arithmetic average sale prices.

## 3. Dataset Summary

| Category | Housing data | Economic data | Combined |
| --- | ---: | ---: | ---: |
| Monthly records | 262 | 107 | 369 |
| Number of indicators | 12 | 11 | 23 |
| Total indicator values | 3,144 | 1,177 | 4,321 |
| Missing values | 0 | 83 | 83 |
| Valid values | 3,144 | 1,094 | 4,238 |
| Data completeness | 100% | 92.95% | 98.08% |

The combined record count is the sum of rows in both datasets, not the number of unique months. Indicator totals exclude date fields.

## 4. Data Matching and Time Periods

The datasets cover different time periods. Before comparing housing prices with economic indicators, I need to match records by year and month.

| Dataset | Start date | End date | Months |
| --- | --- | --- | ---: |
| Housing | January 2005 | October 2026 | 262 |
| Economic | January 2018 | November 2026 | 107 |
| Overlapping period | January 2018 | October 2026 | 106 |

- **Matching months:** 106
- **Housing-only months:** 156
- **Economic-only months:** 1

The number of valid matching records may be lower when an economic indicator contains missing values.

## 5. Files Referenced

| Filename | Source | Description |
| --- | --- | --- |
| `homestrend-combined-market-view.csv` | HomesTrend | Ottawa economic indicators |
| `MLS_HPI-Nov-2026.zip` | CREA | Original downloaded ZIP archive |
| `Seasonally Adjusted (M).xlsx` | CREA | Monthly seasonally adjusted housing workbook |
| `AverageHousePrice_Seasonally_Adjusted.csv` | Converted from Excel | Housing data used in my Python program |

## 6. Understanding the Three Vs of Data

### 6.1 Volume

Volume refers to the amount of data collected and stored. My project contains 369 records across two datasets, 23 indicators, and 4,321 individual indicator values, including 83 missing values.

### 6.2 Velocity

Velocity refers to how quickly new data is collected and updated. Both datasets are organized by month. As new data becomes available, I can update my datasets and run my Python program again.

### 6.3 Variety

Variety refers to the different types of data collected. My project includes housing prices, price indexes, percentages, interest rates, exchange rates, oil prices, population statistics, immigration numbers, and consumer confidence scores. These indicators use different units and describe different aspects of the housing market and economy.

## 7. Data Quality and Management

- Keep original downloaded files for future reference.
- Record the download date when updating datasets.
- Match records by year and month before comparing indicators.
- Exclude missing values from relevant calculations instead of treating them as zero.
- Check units and definitions before comparing indicators.
- Verify CSV column names, date formats, and numerical values.
- Use valid matching records for correlation and time-lag analysis.

## 8. My Understanding

Through this project, I learned that collecting data is only the first step in data analysis. I also need to understand how much data is available, how often it is updated, and what types of information it contains. These three characteristics are known as volume, velocity, and variety.

I also learned that missing values and different date ranges can affect statistical results. Preparing and organizing data correctly is important for producing meaningful graphs and reliable calculations.

## 9. My Analysis

The housing dataset contains 262 monthly records with no missing values. The economic dataset contains 107 monthly records and 83 missing indicator values, most of which come from consumer confidence and inflation.

Although the datasets cover different time periods, they share 106 matching months. This provides historical data for exploring relationships between housing prices and economic indicators.

My Python program helps me organize the datasets, match dates, handle missing values, calculate statistics, and create graphs. By preparing the data carefully, I can better understand Ottawa's housing market and investigate how different economic conditions may influence housing prices.
