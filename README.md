# Booked vs kept: what did this shop really sell?

A Power BI Desktop report on a real UK online gift retailer (UCI Online Retail, 541,909 order lines, 1 Dec 2010 to 9 Dec 2011).

![Page 1: booked vs kept sales](screenshots/1-what-we-really-sold.jpg)

## The question

If the sales report says £10.25M, how much of that did the shop keep, and can you trust the best-seller list?

## What the data says

- £10.25M was booked, £515K was cancelled, £9.73M was kept. That is a 5.0% cancellation rate.
- **The number 2 best seller sold nothing.** "Paper Craft, Little Birdie" shows £168K booked. It was one order for 80,995 units on 9 Dec 2011, cancelled the same day.
- Number 6, the ceramic storage jar, drops from £82K booked to £4K kept, mostly because of one same-day cancellation of 74,215 units.
- **62% of all cancelled value was reversed the same day**: same customer, same date, same amount. Without those, the cancellation rate is 2.0%.
- Three cancellations make up 55% of all cancelled value.

![Page 2: where cancellations come from](screenshots/2-where-cancellations-come-from.jpg)

## What I'd tell the sales manager

1. Report kept sales next to booked sales, and rank products on kept.
2. Add a check on unusually large quantities or order values at entry. Catching just three orders would have removed more than half of the cancelled value.
3. Track same-day reversals separately. They look like entry mistakes, so they shouldn't be read as unhappy customers. The data doesn't record a reason, so I'd confirm this with the order team first.

## How it's built

- `analysis/build_data.py` cleans the raw file (duplicates, postage, bank charges, fees, discounts, zero-price lines) into three small tables.
- Star-style model: Orders and Product Sales as facts, Calendar and Products as dimensions.
- DAX measures for booked, cancelled, kept, cancellation rate and same-day reversals. For example:

```dax
Cancelled Value = -CALCULATE(SUM(Orders[Value]), Orders[Type] = "Cancellation")
Net Sales = [Booked Sales] - [Cancelled Value]
Rate without Same-day = DIVIDE([Later Cancellations], [Booked Sales] - [Same-day Reversals])
```

- The model, Power Query and all measures are readable as text in `powerbi/model/`.
- Totals in the report were checked against pandas.

## What nearly went wrong

Order 556444 has 60 picnic baskets at £649.50 each, £38,970 in total. Three minutes later it was reversed, but under the code "M" (Manual), not the basket's code. Filtering out manual lines, which looks like sensible cleaning, removes the reversal and leaves the wrong order in sales. The script matches the two by hand.

## Limits

- December 2011 only has 9 days.
- About a quarter of the raw lines have no customer ID, so same-day reversals can only be found for known customers.
- There is no cost data, so this is sales, not profit.

## Open it

- Easiest: download `powerbi/RetailSales.pbix` and open it in Power BI Desktop. The data is already inside.
- Project version: unzip `powerbi/RetailSales-project.zip`, open `RetailSales.pbip`, set the `DataFolder` parameter to your copy of the `data` folder (keep the final `\`), then refresh.

## Data and licence

Chen, D. (2015). Online Retail. UCI Machine Learning Repository, dataset 352, CC BY 4.0. Tables in `data/` are cleaned and aggregated from it. Code under MIT.
