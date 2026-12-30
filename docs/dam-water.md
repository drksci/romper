# First look: water on the dam

**Water on the tailings dam showed three of five plant starts within about five weeks. It showed only one of four stops, and never beat the company's own news.** This was a quick look at setup mines, not a pass or fail under the [test plan](test-plan.md).

## What we did

We measured the share of each dam under water in every usable Sentinel-2 image for about a year either side of a known start or stop. That is 1,594 images across 11 dam outlines at 9 mines. One rule was used everywhere: raise an alert on the third image in a row above, or below, 3% water.

| Mine | Event | Date | Alert | Result |
|---|---|---|---|---|
| Karlawinda | Start | 30 June 2021 | 7 July 2021 | **Found**, 7 days after |
| Gruyere | Start | 30 June 2019 | 7 July 2019 | **Found**, 7 days after |
| King of the Hills | Start | 12 May 2022 | 19 June 2022 | **Found**, 38 days after |
| Kathleen Valley | Start | 31 July 2024 | 8 January 2024 | Too early to count, by 205 days. Perhaps water stored before start-up |
| Bellevue | Start | 25 October 2023 | None | Missed. Water stayed near zero |
| Bald Hill | Stop | 13 November 2024 | 7 December 2024 | **Found**, 24 days after |
| Dalgaranga | Stop | 8 November 2022 | None | Missed. The pond stayed for a year |
| Savannah | Stop | 8 January 2024 | None | Missed. Always wet, and wetter in the rainy season |
| Ngungaju | Stop | 1 December 2024 | None | Not a fair test. The dam we outlined was already dry. It turned wet on 5 May 2026 |

## What it means

- **Water appearing on a dry dam is a good sign of a start.** Before each start that was found, the dam had almost no water for about a year.
- **Water staying does not mean the plant is running.** Ponds outlast the plant and fill with rain.
- **It has not led the news.** All four alerts came after the company had announced the event.

## Limits

- The 3% level was chosen after seeing the charts, so these dates flatter the method.
- Dam outlines were drawn from images that are often later than the event.
- False alarms and a rain-only comparison have not been scored. A second outline at Dalgaranga, inside the waste dump, switched six times. A second dam at King of the Hills turned wet ten months after the start.

The series is in `data/results/dam_water.csv`, and `scripts/dam_water.py` repeats the scoring.
