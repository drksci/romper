# Methods and test plan

Each method answers one question and is tested alone. Methods are combined only after each has passed by itself.

## The goal

**Spot something at a site that will change the next company report, early enough to trade before the market knows.** So each method has to pass three gates, in order:

| Gate | Question | Measured against |
|---|---|---|
| **1. Detect** | Do we see real changes, without many false alarms? | The list of dated starts and stops |
| **2. Lead** | Did we know before it was published, and did it predict the surprise in the next report? | Quarterly output against what was expected, using only what was public that day |
| **3. Trade** | Did acting on the alert make money after costs? | Share prices, from the first trading day after the alert |

A method that fails a gate does not go on to the next. Starts and stops test gate 1 only, because most were announced at once or ahead of time. Gate 2 needs a different list: **quarters that surprised**.

### Gate 2: the surprise test

- **When:** each alert is frozen on the last trading day before the report. A quarterly report usually comes about four weeks after the quarter ends, so the whole quarter can be seen first.
- **Expected output:** company guidance where it exists, otherwise the same as last quarter. Analyst forecasts would be better but are not free.
- **A surprise** is output at least 10% above or below what was expected.
- **Pass:** at mines not used for setup, at least 60% of alerts are followed by a surprise in the direction we said, and that is at least 1.5 times the rate with no alert. This needs at least 30 alerts.
- **First reports only.** A quarter counts only if we hold its first report, published within 31 days of the quarter ending. Of the 53 changes we have, 11 qualify so far, because many figures were copied from later documents.
- **Already announced?** If the company had published the news before our alert, the alert scores nothing.

Gate 3 uses the trader in [decision 6](decisions/0006-knowledge-bundle.md), and its rule is written before prices are looked at. Until gate 2 is passed, no result is evidence about returns.

## Methods

| | Method | Question it answers | Data | Status |
|---|---|---|---|---|
| **A** | Dam wetness | Is fresh tailings arriving, and at which dam? | Sentinel-2, 10–20 m | **[First look done](dam-water.md).** Sees some starts, few stops |
| **K** | Night lights | Has the plant or camp gone dark? | NASA Black Marble, about 500 m | **[First look done](night-lights.md).** Confirms stops, shows building before starts |
| **B** | Radar disturbance | Did the ground change between two passes? | Sentinel-1 | **Test now** |
| **C** | Digging | Are the pit, dumps and stockpiles changing? | Sentinel-2, 10 m | Next |
| **D** | Wall raises | When was a dam wall raised? | Sentinel-2, 10 m | Next |
| **E** | Dam height | How many tonnes were added over a year? | ICESat-2 and GEDI lidar | Parked. Suits yearly checks. [Calibration failed its rule](decisions/0005-karlawinda-calibration.md), and GEDI is one pass short of its own |
| **F** | Plant ceiling | What is the most the mill could treat? | Company and regulator documents | In use as a limit. Checked at one mine |
| **G** | Sharp images | What is happening at the plant? | 20 cm to 1 m images | Parked until A or B shows where to look |
| **H** | Dam outline | Does the dam's area track tonnes? | Sentinel-2, 20 m | **Dropped.** Forecast error 10.4%, against 9.3% for a simple forecast |
| **I** | Tailings edge | Does the edge of the tailings show height? | Sentinel-2, 10 m | **Dropped.** Off by 4.1 m on average |
| **J** | Trained model | Can A to F together forecast output? | Results of the others | Last, and only if one of them passes |

## Start from the trade

A method is only worth building if someone could act on it before the next report. That rules some things out, however sound they are.

| Step | Question | If the answer is no |
|---|---|---|
| **1. Prize** | If we knew this perfectly in advance, would it have made money? | Stop. No measurement can help |
| **2. Physics** | Is it large enough to see from space within weeks? | Stop, or find another sign of it |
| **3. Detect** | Do we see it at known events, without many false alarms? | Try the next method |
| **4. Lead** | Do we see it before the company says so? | Keep it only as a check |
| **5. Trade** | Does it pay after costs at mines we have not used? | Stop |

**Step 1 comes first now.** We had been working from step 3. A first check at four trades found that knowing tonnes milled was not enough: shares moved about 9% on reports, but not in the direction of the tonnes. The next job is to widen that to at least 30 reports and see which facts did move prices: tonnes, grade, cost, guidance, or a start-up running early or late.

**Quarterly tonnes from height is out.** A large mill adds about 1.1 Mt a quarter. At 1.5 t/m³ over 1 km² that raises the dam 0.73 m. To see a 10% surprise we would need the average height to within about 2.5 cm, and free data gives 30 to 40 cm. A yearly figure may be possible, but comes too late to trade.

## Know the storage first

What can be seen depends on where the tailings go. Each mine's type is looked up in public documents before any method is tried on it.

| Storage | What it looks like | Useful | Not useful |
|---|---|---|---|
| Slurry dam, one or more cells | Sand settles near the outlets and fine slimes near the pond. The beach dries from the edges | Dam water, beach drying | Pond alone, as a sign of a stop |
| Thickened | Steeper beach, little pond | Beach wetness, radar | Dam water |
| Filtered dry stack | Like a waste dump | Growth, colour | Dam water |
| Old pit | Filled below ground, often under water | Pit lake level | Height, once under water |
| Paste fill underground | Nothing at the surface | Lights, plant, stockpiles | Every dam method |
| Mixed with waste rock | Inside a dump | Lights, plant, stockpiles | Every dam method |

This explains some misses. Bellevue is an underground mine, so if it sends tailings back underground its dam would show little water. That still has to be checked. These are general engineering patterns and have not been confirmed mine by mine.

**What colour can add:** tailings are the same minerals as the ore, ground fine. Colour can suggest fresh or old, oxide or fresh rock, and wet or dry. It cannot give tonnes or grade.

## The order we try things

1. **Simple and quick.** One measurement and one threshold, on known events, in a day. [Dam water](dam-water.md) was the first.
2. **The next most logical.** Methods chosen to cover what the simple ones missed.
3. **Inventive.** Anything goes, once we know which gaps are left. It is scored the same way.

| Stage | Idea | Why | Covers |
|---|---|---|---|
| 1 | Dam water | Free, and strong at some starts | Starts |
| 1 | [Night lights](night-lights.md) (done) | Free and nightly. Three of three closed mines went dark | Stops, and building before starts |
| 1 | Heat | Free. Suits kilns and smelters more than gold plants | Sites with furnaces |
| 2 | Radar disturbance | Sees through cloud. Trucks and wet tailings change the surface | Cloudy sites, digging |
| 2 | Drying of the tailings beach | The beach may dry while the pond stays | Stops with a lasting pond |
| 2 | Stockpile size | A mill running ahead of the pit shrinks it | Output between start and stop |
| 3 | Wall shading, tyre tracks, tank colour, a trained model | Untested ideas | Whatever is left |

## Choosing the method to suit the site

No single method works everywhere, and conditions change between images. So the end result should pick from several, by context:

| Context | Prefer | Avoid |
|---|---|---|
| Dry dam, dry climate | Dam water | |
| Pond that never dries, or a wet season | Night lights, beach drying | Dam water |
| Cloud | Radar | Anything optical |
| Underground mine with paste fill | Night lights, plant | Dam water |

These are starting guesses from nine mines. Three rules keep the choice honest:

- **Each method is scored alone first.** Only ones that work somewhere can be chosen.
- **The choice uses only what was known that day,** and is recorded with its reason.
- **The chooser is scored as one method,** on mines not used to build it. Otherwise it could pick whichever method happened to be right.

## What others have found

From search summaries. The papers still need to be read in full.

| Study | Finding | Use to us |
|---|---|---|
| [Thermal infrared and firms](https://resolve.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/nowcasting-firms-operating-activities-from-satellite-data-on-thermal-infrared-radiation/9298EBE11C14AAF091E261E286536DD1) (JFQA) | Satellite heat predicts later stock returns, most for companies that are hard to follow | Closest to our goal |
| [Cement output from space](https://www.banque-france.fr/system/files/2023-06/wp916.pdf) (Banque de France) | Heat at kilns beat standard forecasts of output | One simple measure can work |
| [Tailings moisture](https://papers.acg.uwa.edu.au/p/2115_25_McDonald/) (Fortescue, 2021) | Maps beach moisture from satellites | Supports beach drying |
| [Radar at Talabre](https://meetingorganizer.copernicus.org/EGU25/EGU25-13461.html) (EGU 2025) | Tailings are smooth when wet and rough as they dry | Radar could see drying |
| [Excavated volume](https://www.dlr.de/en/latest/news/2023/04/new-tandem-x-global-dataset-topographic-changes-on-earth-measured) (DLR) | Radar heights gave about 490 million m³ dug at one mine over several years | Works for volume, but too rarely to lead a quarterly report |

We found no paper that turns free satellite images into a mine's tonnes, or that tests lead time on mine stoppages.

## What we test first

A and B, because both can show a mill starting, stopping or switching dams. Those are dated events, so a test can be clear about right and wrong. Quarterly tonnes are a second check, because most quarters look alike.

## Backtest data

| Data | Used for | Have | Need |
|---|---|---|---|
| Dated events: first ore, stoppages, new dams, restarts | The answer to check against | [31 events at 21 mines](https://github.com/drksci/romper/blob/main/data/truth/events.csv) | At least 20, over at least 8 mines. **Met**, with the limits below |
| Quiet periods at the same mines | Counting false alarms | A rule, below | At least 1 year per mine |
| Tonnes milled each quarter, with guidance and report date | Gate 2 | 58 quarters, 5 mines, no guidance | At least 60 surprises. We have 14 (9 up, 5 down) in 53 quarter-to-quarter changes, so roughly 20 or more mines |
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
- **Mines already studied are used for setup only:** Karlawinda, Gruyere, Bellevue, Kathleen Valley, and Ngungaju, which is in the Pilgangoora images. The rest take turns in alphabetical order. That gives 13 setup mines and 8 scoring mines. The first version of this list put Karlawinda and Gruyere in the scoring half. It was corrected before any event was tested.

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

**A method passes gate 1** if, at mines not used to set it up, it finds at least 70% of events with no more than one false alarm per mine per year. It must also beat an alert that follows rainfall alone.

**The sweet spot** is the longest gap between images that, compared with the best step, finds no more than one fewer event, raises no more false alarms and adds no more than 14 days of delay.

These limits are fixed now, before any of the results are seen. Detection settings are chosen on half the mines and scored once on the other half.

## Order of work

1. ~~List the events and quiet periods. **Stop if fewer than 20 events can be dated.**~~ Done.
2. Collect Sentinel-2, Sentinel-1 and rainfall for those mines.
3. Run A and B separately at every step.
4. Keep, change or drop each one, and record the decision.
5. Only then test A and B together.
6. Build the list of surprises and run gate 2 on whatever passed.
7. Run gate 3 only if gate 2 passes.
