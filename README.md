# Divar Car Advertisement Analysis

Dashboard(Page 1)

![Dashboard Page 1](./assets/dashboard_page_1.png)

Dashboard(Page 2)

![Dashboard Page 1](./assets/dashboard_page_2.png)

## Overview

This project collects, processes, stores, and analyzes car sale advertisements published on **Divar**, an online classifieds platform in Iran.

The goal is to transform scattered advertisement information into a structured dataset that can be used to examine vehicle characteristics, advertised prices, geographic distribution, seller behavior, and the timing of advertisement publication and promotion (Ladder).

The project covers the full data workflow:

1. Inspect Divar's website and identify the APIs used to retrieve advertisements.
2. Collect advertisement listings and retrieve the details of each advertisement.
3. Clean, standardize, and preprocess the collected data.
4. Create analytical features through feature engineering.
5. Store processed data in PostgreSQL.
6. Build interactive analytical dashboards in Power BI.

## Project Objectives

The collected data can be used to:

- Compare advertised vehicle prices by brand, model, production year, and mileage.
- Analyze the distribution of vehicles by technical and visual characteristics.
- Examine the geographic distribution of advertisements across cities and districts.
- Compare advertisements posted by private sellers and dealerships.
- Analyze advertisement publication time and the use of Divar's Ladder feature.

The intended output is not limited to scraped data. It is an integrated workflow for data collection, preparation, storage, and analysis.

## Data Collection

### Website and API Investigation

Divar loads search results incrementally through an **Infinite Scroll** mechanism. The initial page displays 24 advertisements; further advertisements are loaded as the user scrolls.

Inspection of the website with Google Chrome Developer Tools, particularly the Network panel, showed that the browser retrieves advertisement data through JSON API responses. This made it possible to collect listing data by calling the relevant API directly instead of automating browser scrolling.

### Advertisement Listing API

The endpoint identified for retrieving advertisement listings is:

```text
https://api.divar.ir/v8/postlist/w/search
```

The response contains a `list_widgets` section holding the advertisement cards. Each response contains up to 24 advertisements.

The collection process uses the `last_post_date` value returned by one response as an input to the next request. This allows the scraper to retrieve successive batches of advertisements.

For example, collecting 1,000 advertisements requires 42 requests when each response contains 24 records: 41 full batches (984 advertisements) and a final batch of 16.

### Advertisement Details API

The listing response provides initial advertisement information and a unique `token` for each advertisement. The token is used to retrieve the full details of that advertisement through a separate API request.

The details collection process is therefore divided into two stages:

1. **Listing collection:** call the search API and extract the initial advertisement information and its token.
2. **Details collection:** use each token to request the corresponding advertisement's additional information.

The initial listing data and the retrieved details are combined and saved as CSV output for subsequent processing.

## Scraping Workflow and Error Handling

The scraper is designed to retrieve a configurable number of advertisements through consecutive API requests.

### Listing Collection Cycle

1. Build a JSON request payload containing the required parameters, including `last_post_date`.
2. Send the request to Divar's listing API.
3. Read the JSON response and extract advertisement records from `list_widgets`.
4. Extract the updated `last_post_date`.
5. Use that value in the next request.
6. Continue until the requested number of advertisements has been collected.

### Details Collection Cycle

1. Read the tokens collected during listing extraction.
2. Send a separate details request for each token.
3. Process the JSON response.
4. Save the retrieved details.
5. Repeat for the remaining tokens.

### HTTP Status Codes

The scraper accounts for the following response codes:

| Status code | Meaning | Handling |
|---|---|---|
| `200` | Request completed successfully. | Store the retrieved advertisement data. |
| `404` | The advertisement is no longer available or cannot be found. | Keep an empty record where appropriate and log the error, token, row number, and timestamp in `scraping_errors.csv`. |
| `429` | Too many requests. | Log the error, token, row number, and timestamp in `scraping_errors.csv`. |

The project report notes that the scraping request timing was designed to make `429` responses uncommon, although changes to Divar's website or request restrictions may affect this.

### Duplicate and Price Filtering

![ads-0-1000](./assets/ads_scraper_0_1000.png)

![ads-1000-2000](./assets/ads_scraper_1000_2000.png)

During collection, the system excludes:

- Advertisements with prices outside the accepted range: `[10^8, 5 × 10^11]`.
- Advertisements whose tokens already exist in the collected data.

The report describes two collection runs of 1,000 advertisements each:

| Run | Advertisements checked | Invalid-price records | Duplicate records | Records extracted |
|---|---:|---:|---:|---:|
| First run | 1,000 | 51 | 0 | 949 |
| Second run | 1,000 | 53 | 699 | 248 |
| **Total** | **2,000** | **104** | **699** | **1,197** |

These figures describe the two runs documented in the report.

## Data Cleaning and Preprocessing

Raw advertisements may contain missing values, duplicate records, invalid values, and inconsistent formats because information is entered by different users and advertisement fields are not always completed consistently.

The preprocessing stage addresses these issues before the data is used for analysis.

### Missing Values

Some missing values are associated with advertisements that returned a `404` response during details extraction. Since their details could not be retrieved, the corresponding fields are represented as `NULL`.

### Duplicate Records

Repeated values in descriptive fields do not necessarily indicate duplicate advertisements. For example, many vehicles can have the same color, city, mileage, or model.

The project therefore focuses on duplicate advertisement identifiers, particularly repeated tokens or links. Records with duplicate tokens are removed from the analysis dataset to avoid counting the same advertisement more than once.

### Standardization

The following standardization tasks are described in the project:

- Convert numeric values stored as strings into suitable numeric data types.
- Remove or separate formatting characters such as thousands separators, the Persian word for month, and the toman currency unit.
- Standardize vehicle production years when they appear in both Gregorian and Solar Hijri formats.
- Express vehicle prices in **billion tomans** to make them easier to read and compare. For example, `4,200,000,000` tomans is represented as `4.2`.
- Split publication and Ladder timestamps into separate date and time components, including year, month, day, and hour.
- Separate the relevant address information from the last-publication field.
- Correct cases where vehicle brands and models have been entered inconsistently.

## Feature Engineering

New analytical fields are created from the original advertisement and vehicle attributes. These features support more detailed comparisons of vehicles, selling conditions, seller types, and advertisement timing.

### Features Added

| Feature | Description |
|---|---|
| `Id` | A unique identifier assigned to each record, used for data management and Power BI analysis. |
| `Overall Condition` | A combined assessment based on engine, gearbox, chassis, and body condition. |
| `Payment Type` | Classification of the advertisement's payment or selling condition. |
| `Seller Type` | Classification of the seller as private or dealership. |
| `Average Annual Mileage` | Vehicle mileage divided by the vehicle's age. |
| `Age Category` | Vehicle age grouped into defined ranges. |
| Publication and Ladder time categories | Time-of-day groups used to analyze when advertisements are published and promoted. |
| `Time To Ladder` | Time between the initial publication and Ladder use, stored in days. |

### Overall Vehicle Condition

The engine, gearbox, chassis, and body condition fields are combined to classify each vehicle into one of five groups:

- **Healthy:** engine and gearbox are healthy and sealed, the chassis is healthy and sealed, and the body is healthy or has only minor scratches.
- **Healthy with Minor Defects:** the engine, gearbox, and chassis meet the healthy criteria, while one body panel has been repainted.
- **Repaired or Repainted:** includes cases such as a replaced engine, repaired gearbox, repainted chassis, or body condition outside the first two groups.
- **Needs Repair:** includes an engine requiring repair, a gearbox with a minor fault or requiring major repair, or a damaged chassis.
- **Unspecified:** used when the available condition information is insufficient to determine an overall classification.

### Payment Type

Advertisement titles and descriptions are examined to classify selling conditions into these groups:

- Cash
- Installment
- Exchange
- Registration
- Below Market Price

### Seller Type

Advertisements are classified into two seller groups:

- Private
- Dealership

This classification is derived from patterns in the advertisement's `Location` information.

### Average Annual Mileage

Average annual mileage is calculated by dividing the vehicle's total mileage by its age.

The resulting values are grouped as follows:

| Category | Average annual mileage |
|---|---:|
| Low mileage | Less than 20,000 km/year |
| Normal mileage | 20,000–25,000 km/year |
| High mileage | More than 25,000 km/year |

### Vehicle Age Category

Vehicles are grouped according to their calculated age:

- 0–5 years
- 5–10 years
- More than 10 years

### Publication and Ladder Time Categories

The hours of the day are divided into six four-hour intervals to analyze advertisement publication and Ladder activity:

- `00:00–04:00`
- `04:00–08:00`
- `08:00–12:00`
- `12:00–16:00`
- `16:00–20:00`
- `20:00–24:00`

### Time To Ladder

`Time To Ladder` represents the elapsed time between the initial publication of an advertisement and the time it is Laddered. It is calculated from the difference between the two timestamps and stored in days.

## Database

Processed data is stored in **PostgreSQL**, in a database named:

```text
divar_auto
```

PostgreSQL was selected to provide centralized storage and to avoid relying on CSV files as the direct, long-term data source for Power BI.

The database provides a connection between data collection and dashboard reporting:

1. The scraper collects new advertisement data.
2. The data is cleaned, standardized, and enriched.
3. Processed data is inserted into or used to update the relevant database tables.
4. Power BI connects to PostgreSQL using the server host, port, and database name.
5. Refreshing the Power BI reports retrieves the updated data.

This structure separates data collection and processing from analysis and visualization.

## Power BI Dashboards

Power BI is used to present the processed data through interactive dashboards, including charts, KPIs, filters, and detailed tables.

The project contains two dashboards with different analytical purposes.

### 1. Vehicle Information Analysis

This dashboard focuses on the characteristics and condition of listed vehicles. It contains eight main sections:

1. **Vehicle filters:** filter by brand, model, production year, fuel type, and gearbox type.
2. **Price and mileage scatter plot:** examine the relationship between advertised prices and vehicle mileage.
3. **Key indicators (KPIs):** display the total number of vehicles and the number of installment and registration advertisements.
4. **Vehicle color distribution:** compare the number and share of vehicles by color.
5. **Vehicle age distribution:** examine the distribution of vehicles across age groups.
6. **Average annual mileage:** compare low-, normal-, and high-mileage vehicles.
7. **Overall vehicle condition:** display the five overall condition groups.
8. **Vehicle details table:** show brand, model, production year, mileage, color, remaining insurance, price, payment type, fuel type, gearbox type, chassis, engine and body condition, and the advertisement link.

### 2. Advertisement and Ladder Performance Analysis

This dashboard focuses on the geographic and temporal distribution of advertisements and seller behavior around the Ladder feature.

Its main sections include:

1. **Advertisement filters:** filter by brand, model, Tehran municipality region, and seller type.
2. **Average time to Ladder:** show the average elapsed time between initial publication and Ladder use.
3. **Geographic map:** display advertisement locations and their concentration across Tehran.
4. **Advertisement distribution by Tehran municipality region:** compare advertisement counts across regions.
5. **Laddered versus non-Laddered advertisements:** compare the number of advertisements that used the Ladder feature with ordinary advertisements.
6. **Publication time distribution:** examine the hours when advertisements are published.
7. **Ladder time distribution:** examine the hours when sellers use the Ladder feature.

Together, the dashboards provide two complementary views: the first focuses on vehicles and their characteristics, while the second focuses on advertisements and the geographic and temporal patterns of seller behavior.

## Results and Data Quality

The report documents an experimental extraction in which **18,000 advertisements** were examined across 13 stages. After applying the initial filters, **11,612 advertisements** were stored in the dataset.

These figures refer to that specific extraction experiment and should not be interpreted as the total number of records in every version of the project dataset.

The project also documents common data-quality issues in user-submitted advertisements, including:

- Extra digits entered in vehicle prices.
- Prices entered with too few zeros (for example, entering `4230` instead of `4,230,000,000`).
- Incorrect brand or model information, including cases where the vehicle being offered in an exchange is entered as the advertised vehicle.
- Voucher-sale advertisements whose prices differ from the price of a complete vehicle.

Preprocessing and filtering reduce the impact of these issues, but cannot guarantee that every incorrect value is detected.

## Limitations

The project report identifies the following limitations:

1. **Dependence on user-provided information:** advertisements may contain typing errors, unrealistic prices, incomplete information, or mismatches between vehicle details and descriptions.
2. **Difficulty identifying special advertisement types:** voucher sales, exchanges, and other special selling conditions may affect price analysis if they are not correctly identified.
3. **Changes to Divar's website and APIs:** changes in API structure, response formats, or request limits may affect the scraper. Some advertisements may also become unavailable before their details are retrieved.
4. **Advertised prices are not transaction prices:** the dataset contains seller-provided asking prices, which may differ from final sale prices.
5. **Incomplete behavioral information:** views, buyer contacts, negotiations, and final sale outcomes are not available. Therefore, the data cannot establish whether Ladder use directly leads to a successful sale.

## Future Development

The report identifies several possible improvements:

- Develop statistical and machine-learning methods to detect unrealistic prices and outliers.
- Improve the detection of voucher, exchange, and other special-sale advertisements through title and description analysis.
- Improve the detection of inconsistencies between the selected brand/model and the advertisement text.
- Improve duplicate-advertisement management and identify changes to advertisements across collection runs.
- Schedule regular data extraction and updates to analyze market changes over time.
- Add new Power BI indicators and visualizations, particularly for price changes, comparisons between private sellers and dealerships, and seller behavior around Ladder use.
- If additional data becomes available, include advertisement views and final sale status to support a more complete analysis of advertisement performance and Ladder use.

## Technologies

The project report identifies the following main technologies:

- **Python** — data collection, processing, preprocessing, and feature engineering.
- **Divar APIs** — retrieval of advertisement listings and individual advertisement details.
- **PostgreSQL** — centralized storage of processed data.
- **Microsoft Power BI** — interactive dashboards and analytical visualization.
