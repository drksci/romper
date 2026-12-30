# Scorecard

Every experiment gets one row here, whether it worked or not. The question is always the same: **does this tell us something that moves the share price, before the next report?**

## Scores against the marks

🟢 **Proven** goes on to be tested against the news. 🟡 **Promising** earns one improved retest, never a trade. 🔴 **Not shown** is dropped, or the question changes. ⚪ is not measured. A method's grade is its worst mark.

| Method | Measure | Score | 🟡 Promising | 🟢 Proven | Mark |
|---|---|---|---|---|---|
| **Night lights** | Events found | **67%** (6 of 9) | 50% | 70% | 🟡 |
| | False alarms a year | not measured | 2 or fewer | 1 or fewer | ⚪ |
| **Dam water** | Events found | **44%** (4 of 9) | 50% | 70% | 🔴 |
| | False alarms a year | **0.15** | 2 or fewer | 1 or fewer | 🟢 |
| **Rain alone** (control) | Events found | **44%** (7 of 16) | 50% | 70% | 🔴 |
| | False alarms a year | **1.77** | 2 or fewer | 1 or fewer | 🟡 |
| **Change on the dam** | Odds the link to tonnes is chance | **8.1%** | 10% | 5% | 🟡 |
| | Forecast error | **10.4%** | 9.3% | 9.3% | 🔴 |
| **Colour** | Correct at unseen mines | **60%** | 65% | 75% | 🔴 |
| | Correct at the worst mine | **52%** | 55% | 65% | 🔴 |
| **Knowing tonnes perfectly** | Trades won | **25%** (1 of 4) | 50% | 60% | ⚪ too few |
| | Average profit | **-11.4%** | above 0% | 2% | ⚪ too few |
| **Tonnage surprises at gold producers** | Quarters with a 10% surprise | **2** of 18 | 10 | 15 | 🔴 |
| **Gas use** (Telfer) | Direction of tonnes right | **72%** (18 of 25) | 60% | 70% | 🟢 |
| | Odds the link to tonnes is chance | **0.01%** | 10% | 5% | 🟢 |
| | Shutdowns where gas fell 30% | **50%** (2 of 4) | 50% | 70% | 🟡 |
| **Radar stillness, tyre tracks** | Events found | not tested | 50% | 70% | ⚪ |

The Proven marks were set before the results. The Promising marks were added on 30 December 2026, after these results were known, so they only decide what gets a second try. All scores are from setup mines, and Proven in full needs the unseen mines.

**Gas use, checks made after the score:** guessing from the time of year alone gets the direction right in 19 of 25 quarters, so 72% is not evidence by itself. With the time of year removed, the link to tonnes is still strong (0.80). Forecast error is 7.9%, against 10.9% for repeating last quarter and 7.4% for the average so far. All of it is one mine.

**Tonnage surprises:** the test was to see whether a 10% surprise in ore milled moved the share price. At five ASX gold producers over the last year, ore milled moved that much in 2 of 18 quarters, so the test stopped before any price was looked up. Gold output moved that much in 6 of 19. The list of companies dates from November 2022, only 7 of the 12 were searched, and some first announcement dates are unconfirmed. Facts are in `data/truth/production_surprises.csv`.

## Every experiment

| # | Experiment | Rule set first? | Sample | Result | Before the news? | Decision |
|---|---|---|---|---|---|---|
| 1 | Whole-mine change against tonnes | Yes | 2 mines, 21 quarters | No reliable link | – | Dropped |
| 2 | Dam outline against tonnes | Yes | 5 mines | 10.4% error, against 9.3% for "same as last quarter" | – | Dropped |
| 3 | Lidar height of one dam | Yes | 1 mine | Failed its rule | No | Dropped. Too coarse for a quarter |
| 4 | [Dam water](dam-water.md) | No | 9 events, 9 mines | 4 of 9 found. 0.15 false alarms a year | No, 15 days after | Keep for starts only |
| 5 | [Night lights](night-lights.md) | Yes | 9 events, 9 mines | 6 of 9 found | Stops no. Building work yes | Keep for starts |
| 6 | Rain alone, the control for 4 | Yes | 16 events, 10 mines | 7 of 16 found. 1.77 false alarms a year | – | The bar to beat |
| 7 | Colour: tailings or earthworks? | Yes | 5 mines | 60% at unseen mines, needed 75%. Chance is 50% | – | Failed. Up to 95% when trained on the same mine |
| 8 | Perfect knowledge of tonnes | Yes | 4 trades | 1 of 4 won | – | **Too few to judge.** Widen before measuring more tonnes |

Rows 4 and 6 use the shared scoring code. Row 5 still uses its own first rule, and will be replaced when nine years of lights have been read.

## How often dam water needs an image

| Gap between images | Found, of 9 | False alarms a year | Typical delay |
|---|---|---|---|
| Every usable image | 4 | 0.15 | 16 days |
| 7 days | 4 | 0.15 | 33 days |
| 14 days | 3 | 0.15 | 37 days |
| 30 days or more | 0 | 0.08 or more | – |

More frequent images help. The delay comes mostly from waiting for three images in a row.

## Rules for every experiment

- **Same sample.** Ten Australian setup mines, January 2018 to November 2026, in `data/truth/panel.csv`. The eight scoring mines stay unseen.
- **Same scoring.** Found, false alarms a year, delay and lead, from the gates in the trader. Each is compared with rain, or with the simplest forecast.
- **Rule first.** The rule and pass mark are committed before the data is read. If not, the row says so.
- **One day each,** and at most two settings to adjust.
- **Stuck?** After three tries in a row with no real improvement, change the question. Do not adjust the threshold again.
- **No route to a trade?** Stop, even if the science works.
