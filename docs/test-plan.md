# Methods and test plan

Each method answers one question and is tested alone. Methods are combined only after each has passed by itself.

## Methods

| | Method | Question it answers | Data | Status |
|---|---|---|---|---|
| **A** | Dam wetness | Is fresh tailings arriving, and at which dam? | Sentinel-2, 10–20 m | **Test now** |
| **B** | Radar disturbance | Did the ground change between two passes? | Sentinel-1 | **Test now** |
| **C** | Digging | Are the pit, dumps and stockpiles changing? | Sentinel-2, 10 m | Next |
| **D** | Wall raises | When was a dam wall raised? | Sentinel-2, 10 m | Next |
| **E** | Dam height | How many tonnes were added over a year? | ICESat-2 and GEDI lidar | Parked. Suits yearly checks. [Calibration failed its rule](decisions/0005-karlawinda-calibration.md), and GEDI is one pass short of its own |
| **F** | Plant ceiling | What is the most the mill could treat? | Company and regulator documents | In use as a limit. Checked at one mine |
| **G** | Sharp images | What is happening at the plant? | 20 cm to 1 m images | Parked until A or B shows where to look |
| **H** | Dam outline | Does the dam's area track tonnes? | Sentinel-2, 20 m | **Dropped.** Forecast error 10.4%, against 9.3% for a simple forecast |
| **I** | Tailings edge | Does the edge of the tailings show height? | Sentinel-2, 10 m | **Dropped.** Off by 4.1 m on average |
| **J** | Trained model | Can A to F together forecast output? | Results of the others | Last, and only if one of them passes |

## What we test first

A and B, because both can show a mill starting, stopping or switching dams. Those are dated events, so a test can be clear about right and wrong. Quarterly tonnes are a second check, because most quarters look alike.

## Backtest data

| Data | Used for | Have | Need |
|---|---|---|---|
| Dated events: first ore, stoppages, new dams, restarts | The answer to check against | [31 events at 21 mines](https://github.com/drksci/romper/blob/main/data/truth/events.csv) | At least 20, over at least 8 mines. **Met**, with the limits below |
| Quiet periods at the same mines | Counting false alarms | A rule, below | At least 1 year per mine |
| Tonnes milled each quarter | Second check | 58 quarters, 5 mines | The same for each added mine |
| Every usable Sentinel-2 image | Method A | Karlawinda since 2021 | The other mines |
| Every Sentinel-1 pass | Method B | None | All mines |
| Daily rainfall | Ruling out rain | None | All mines |
| Undisturbed ground near each dam | Comparison | Drawn for 5 mines | Each added mine |

Events come from company reports, each with the date it happened and the date it was published. An event with an unclear date is recorded with its earliest and latest possible dates.

### The event list

20 starts and 11 stops, in 5 countries. What to know before trusting it:

- **17 are dated to within a month.** Another 10 have an exact date for first product only, and tailings start some time before that. 4 are vaguer.
- **6 were checked in the original document.** The other 25 rest on search summaries, because most news sites refuse automated visits. Any event that decides a result is checked by hand first.
- **Some mines will be hard to see.** Cobre Panama and Kamoa-Kakula are cloudy, Finniss makes little wet tailings, and Ngungaju is next to a plant that kept running.

These rules were set before any image of these events was examined:

- **An alert counts as finding an event** from 14 days before its earliest date to 45 days after its latest. Where only first product is dated, the window opens 90 days before it.
- **A period is quiet** from 180 days after a start, or 90 days after a stop, until 90 days before the next event. Any alert then is a false alarm, unless a document shows a real event we had missed.
- **Mines take turns** in alphabetical order between setting up the method and scoring it. 10 or 11 mines fall in each half.

## How often do we need to look?

Start with the most frequent images, then thin out the same series and see when results get worse.

| Step | Method A | Method B |
|---|---|---|
| 1 | Every usable image | Every pass, usually 12 days apart |
| 2 | Weekly | 24 days |
| 3 | Every 2 weeks | 48 days |
| 4 | Monthly | Quarterly |
| 5 | Quarterly | |

**True daily images are not free.** Karlawinda has a clear Sentinel-2 image about every 8 days. Daily means buying Planet images at about 3 m. If every usable image does no better than fortnightly, daily is unlikely to help and we do not buy it. If results are still improving at the most frequent step, we price a daily trial at one mine.

## Scoring

At each step we record:

- **Found:** share of real events detected.
- **False alarms:** alerts per mine per year when nothing happened.
- **Delay:** days from the event to the alert.
- **Lead:** days from the alert to the company's announcement.

**A method passes** if, at mines not used to set it up, it finds at least 70% of events with no more than one false alarm per mine per year. It must also beat an alert that follows rainfall alone.

**The sweet spot** is the longest gap between images that, compared with the best step, finds no more than one fewer event, raises no more false alarms and adds no more than 14 days of delay.

These limits are fixed now, before any of the results are seen. Detection settings are chosen on half the mines and scored once on the other half.

## Order of work

1. ~~List the events and quiet periods. **Stop if fewer than 20 events can be dated.**~~ Done.
2. Collect Sentinel-2, Sentinel-1 and rainfall for those mines.
3. Run A and B separately at every step.
4. Keep, change or drop each one, and record the decision.
5. Only then test A and B together.
