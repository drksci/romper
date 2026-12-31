# Scorecard

Every experiment gets one row here, whether it worked or not. The question is always the same: **does this tell us something that moves the share price, before the next report?**

## Conclusion, 31 December 2026

**The trading project has stopped.** Free data did not show a company's quarter early enough or closely enough, and where the tonnes could be known in advance, trading on them lost money. The same data does follow a mine over years. Nobody has tested whether that is worth paying for.

The full write-up is [Romper](https://drksci.com/romper).

## Scores against the marks

🟢 **Proven** goes on to be tested against the news. 🟡 **Promising** earns one improved retest, never a trade. 🔴 **Not shown** is dropped, or the question changes. ⚪ is not measured. A method's grade is its worst mark.

| Method | Measure | Score | 🟡 Promising | 🟢 Proven | Mark |
|---|---|---|---|---|---|
| **Night lights** | Events found | **31%** (5 of 16) | 50% | 70% | 🔴 |
| | False alarms a year | **0.27** | 2 or fewer | 1 or fewer | 🟢 |
| **Dam water** | Events found | **36%** (5 of 14) | 50% | 70% | 🔴 |
| | False alarms a year | **0.40** | 2 or fewer | 1 or fewer | 🟢 |
| **Rain alone** (control) | Events found | **44%** (7 of 16) | 50% | 70% | 🔴 |
| | False alarms a year | **1.77** | 2 or fewer | 1 or fewer | 🟡 |
| **Change on the dam** | Odds the link to tonnes is chance | **8.1%** | 10% | 5% | 🟡 |
| | Forecast error | **10.4%** | 9.3% | 9.3% | 🔴 |
| **Colour** | Correct at unseen mines | **60%** | 65% | 75% | 🔴 |
| | Correct at the worst mine | **52%** | 55% | 65% | 🔴 |
| **Knowing tonnes perfectly** | Trades won | **25%** (2 of 8) | 50% | 60% | ⚪ too few |
| | Average profit | **-11.3%** | above 0% | 2% | ⚪ too few |
| **Tonnage surprises at gold producers** | Quarters with a 10% surprise | **2** of 18 | 10 | 15 | 🔴 |
| **Gas use** (Telfer) | Direction of tonnes right | **72%** (18 of 25) | 60% | 70% | 🟢 |
| | Odds the link to tonnes is chance | **0.01%** | 10% | 5% | 🟢 |
| | Shutdowns where gas fell 30% | **50%** (2 of 4) | 50% | 70% | 🟡 |
| **Biggest share moves** | Caused by a site event that began 5+ sessions before the news | **2%** (1 of 60) | 10% | 25% | 🔴 |
| **Radar stillness, tyre tracks** | Events found | not tested | 50% | 70% | ⚪ |

The Proven marks were set before the results. The Promising marks were added on 30 December 2026, after these results were known, so they only decide what gets a second try. All scores are from setup mines, and Proven in full needs the unseen mines.

Gas use comes from the [Gas Bulletin Board (WA)](https://gbbwa.aemo.com.au), published by AEMO.

**Gas use, checks made after the score:** guessing from the time of year alone gets the direction right in 19 of 25 quarters, so 72% is not evidence by itself. With the time of year removed, the link to tonnes is still strong (0.80). Forecast error is 7.9%, against 10.9% for repeating last quarter and 7.4% for the average so far. All of it is one mine.

**Tonnage surprises:** the test was to see whether a 10% surprise in ore milled moved the share price. At five ASX gold producers over the last year, ore milled moved that much in 2 of 18 quarters, so the test stopped before any price was looked up. Gold output moved that much in 6 of 19. The list of companies dates from November 2022, only 7 of the 12 were searched, and some first announcement dates are unconfirmed. Facts are in `data/truth/production_surprises.csv`.

**Night lights and dam water, all years:** both were scored again on 2018 to 2026 with their rules unchanged. Night lights went from 6 of 9 under its own first rule to 5 of 16 under the shared rule. Dam water went from 4 of 9 to 5 of 14, and its false alarms rose from 0.15 to 0.40 a year. Neither finds more events than rain alone, though both raise far fewer false alarms.

**A clue, not a result:** six of the ten start-ups had a night-light increase in the nine months before them. This was noticed after scoring, so it needs a rule of its own and mines not used here.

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
| 8 | Perfect knowledge of tonnes | Yes | 8 trades at the five mines with dam measurements | 2 of 8 won, -11.3% on average | – | **Too few to judge.** First run on 4 trades, 1 won |
| 9 | Gas use against tonnes and shutdowns | Yes | Telfer, 28 quarters; 4 shutdowns | 18 of 25 directions right, but the season alone gets 19. 2 of 4 shutdowns found | Yes, about 20 days before the report | Watch Telfer. Use as truth for other methods |
| 10 | Do tonnage surprises move prices? | Yes | 5 companies, 18 quarters | 2 surprises, needed 10. No prices read | – | Stopped. Look at events instead |
| 11 | Dam water, 2018 to 2026 | Rule fixed after row 4 | 14 events, 9 mines | 5 of 14 found. 0.40 false alarms a year | No, 6 days after | Not shown |
| 12 | Night lights, 2018 to 2026 | Yes | 16 events, 10 mines | 5 of 16 found. 0.27 false alarms a year | Starts sometimes, stops no | Not shown. Test early brightening under a new rule |
| 13 | [What caused the biggest share moves?](decisions/0008-biggest-moves.md) | Yes | 12 companies, 60 moves and 60 random days | 3 site events, 1 of them early | – | Not shown |
| 14 | Warm slurry on the dam at night, weather removed | Yes | Telfer, 123 usable nights of 484; 12 during a shutdown | Running nights rank above stopped nights 53% of the time (range 45% to 62%, needed 80%). A coin toss gets 50% | No | Dropped |
| 15 | New ground covered by waste against waste moved | Yes | Karlawinda and Gruyere, 29 quarterly changes, 23 forecasts | No link between changes (0.00). Forecast error 15.4%, the same as repeating last quarter. The slow trend over years does follow | No | Dropped for quarters |
| 16 | [Night lights at start-ups](decisions/0009-start-ups-at-scale.md) | Yes | 61 starts, 45 mines | 31 found, 22% expected by chance. 0.27 false alarms a year | 14 of 61, not clearly better than chance | Not shown |
| 17 | Visible digging against rock moved | Yes | Karlawinda and Gruyere, 30 quarterly changes | Rank correlation -0.03, needed 0.50 | – | Dropped |
| 18 | Ship calls against tonnes shipped | Yes | Grange and Mount Gibson, 59 quarterly changes | Rank correlation 0.79, needed 0.60. Direction right on 38 of 47 large moves | Yes, 75 days into the quarter | Passed |
| 19 | Trades on ship calls | Yes | 40 trades | 52% won, +0.5% on average (range -2.1% to +3.1%). Needed 60% and +2% | – | Not shown |
| 20 | Trades on the exact shipped tonnes | Second result of 19 | 37 trades | 49% won, -0.6% on average (range -4.0% to +2.6%) | – | A better ship count would not help |
| 21 | Ships seen by radar against tonnes shipped | No, a first look | Metro Mining, 12 months | Correlation 0.18. Only 1 to 3 usable passes a month | – | Dropped |
| 22 | Dam heat by day, before and after a stop | No, a first look | 4 mines, 447 Landsat images | Change of +0.2 to +1.7 °C, no larger than ordinary swings | – | Dropped |
| 23 | Early signs in documents, read blind | No, a first look | 92 large price moves, 92 ordinary periods | Possible sign before 24, against 12. No reliable direction | – | Not a rule to trade |
| 24 | Which notices between reports move the shares? | Yes, corrected once | 10 companies, 26 notices | No group reached the ten needed: 8 shipping, 6 restarts, 5 start-ups, 4 stoppages, 3 guidance changes. Routine reports had a large move 27% of the time, against 10% by chance | – | Too few to judge |

Rows 4, 6, 11 and 12 use the shared scoring code. Row 5 used its own first rule, and row 12 replaces it.

Raw ship calls for rows 18 to 20 come from IMF PortWatch and are not kept here, because its terms for passing on the data have not been checked. `scripts/ship_calls.py` fetches them.

Row 24 first passed for stoppages, with 16 notices, because trading halts were counted. Without them four were left. Row 18 uses tonnes from Koolan Island alone for Mount Gibson; Grange by itself scored 0.58, just under the mark.

## Known faults in earlier rows

These are stated, not corrected. The project stopped before they were scored again.

- **Night lights, rows 5 and 12:** an alert counted from the end of its month. The data is out about 30 days later, so leads are overstated. Row 16 uses the later date.
- **Rows 4, 5, 6, 11 and 12:** some Bald Hill events are missing from the list, and November 2026 was a part month.
- **Against rain:** "neither finds more events than rain" is true of the counts, but rain raises four to seven times the false alarms, so the methods are not equal.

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
