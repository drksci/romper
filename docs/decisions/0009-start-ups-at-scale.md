# 9. Test start-ups on enough unseen mines

Status: accepted, 31 December 2026. Written before any light was read at these mines.

## Context

The tests so far were too small to prove a method or rule it out.

| Test | Result | True rate could be (95%) |
|---|---|---|
| Night lights | 5 of 16, 31% | 11% to 59% |
| Dam water | 5 of 14, 36% | 13% to 65% |
| Rain | 7 of 16, 44% | 20% to 70% |

Events at one mine also share its quirks, so ten mines are fewer than they look. Sample sizes needed for an 80% chance of seeing a real effect (two-sided 5% test):

| To show | Independent cases needed |
|---|---|
| 70% found, against a coin toss | 49 events |
| 60% right, when 40% is usual | 49 alerts |
| A correlation of 0.5 | 29 pairs |
| A correlation of 0.3 | 85 pairs |
| An average gain of 2% a trade, with a 10% spread | 196 trades |

At the ten panel mines, lights brightened in the nine months before 6 of 10 start-ups. That clue was found after looking, so it proves nothing until it holds at other mines.

## Question

Do lights brighten before a mine starts, more often than they would by chance?

## Sample

- About 75 start-ups since 2013 at mines never used here, from a list made without looking at lights or prices. Later stops and restarts at the same mines are included.
- Every month from January 2012 to November 2026, so each mine gives years in which nothing happened.
- **Control sites:** 60 developing or idle mines from the Geoscience Australia lists, in the random order saved in `data/truth/startup_controls.csv` (seed 9). The first 60 that are not on the start-up list or within 12 km of a mine on it are used. The start-up list holds only mines that did start, so without these we could not tell how often lights rise at projects that never do.
- Left out before scoring: mines without a checked location, events without 9 months of light before the window opens, and sites whose 5 km circle holds a town or another working mine. The last group is also scored separately.

## Rule, unchanged from the panel

The night-lights detector as it stands in `alerts.py`. No limit is changed.

- **When it is known:** 30 days after the month ends. The old scoring used the month end, which was too early.
- **A start is found** if a brighter alert is known between 275 days before the event and 90 days after it. "Early" means known before the event.
- **A stop is found** if a darker alert is known between 14 days before and 90 days after.
- **Chance:** each mine's alerts are moved together by a random time, wrapping round, 2,000 times. Mines are the unit, so ranges come from resampling whole mines.

## Marks

At least 49 start-ups must be scored. Otherwise the answer is "not enough data".

| Grade | Starts found | Known before the start | False alarms per mine a year | Against chance |
|---|---|---|---|---|
| Proven | 70% or more, and the low end of its range above 50% | 50% or more | 1 or fewer | odds of luck under 1% |
| Promising | 50% or more | 30% or more | 2 or fewer | odds of luck under 1% |
| Not shown | anything less | | | |

Stops are scored the same way but reported as a second result. A pass shows only that the signal is real. Whether it beats the company's own guidance, and pays, are the next two tests.

## Second results, stated now

- Size: does the rise in light grow with the size of the mine? Rank correlation, one pair per mine.
- New mines against restarts, and Australia against elsewhere.
- Output: the change in light against the change in reported ore, quarter by quarter, at the five mines with reports. There are 58 quarters at only five mines, so this can suggest but not prove.

## Settled once the mine list arrived, before any light was read

- The list gave 75 mines, 64 with a location and 44 of those checked against two sources.
- **Which starts count:** the start is dated to within a quarter, and it is the first listed or follows at least 180 days stopped. This leaves out mines that stop every wet season.
- **Shared light:** nine mines sit beside a town, port or other plant and are scored separately. They are marked in `data/truth/startup_sites.csv`. Villages and hamlets were allowed.
- **Main sample now:** 41 starts at 31 mines. The mark of 49 stands. Another 24 starts can join if their location is confirmed from daytime images. That check comes before scoring and does not look at lights.
- Monthly light is the main test, as first written. Nightly light is a separate test with its own rule.
- **Locations checked on daytime images** the same day: 16 of 20 show the mine within about 1.5 km of the point. Amaam North and Ardmore are too far off, and Lewis and Poplar Grove are unclear, so those four are left out. **Final main sample: 62 starts at 45 mines.**

## Result, 31 December 2026: not shown

| | Needed for Promising | Result (95% range) | By chance |
|---|---|---|---|
| Starts found | 50% | 31 of 61, 51% (38% to 64%) | 22% |
| Known before the start | 30% | 14 of 61, 23% (13% to 34%) | 16% |
| False alarms per mine a year | 2 or fewer | 0.27 | |
| Odds of luck, found | under 1% | 0.05% | |

Lights do respond when a mine starts, but usually too late: the middle alert is known 29 days after the start. Alerts known before the start were not clearly better than chance (odds of luck 8.7%). Stops were found 8 times in 54, never early. Sixty control sites gave 0.19 alerts a year.

One start (Andy Well, 2013) was left out for too little earlier light. Nechalacho was moved 2.9 km to its pit before scoring, and 33 more locations were confirmed on daytime images. Size and output links were not worked out.
