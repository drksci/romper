# First look: night lights

**All three stops we could test fairly went dark, to between 12% and 27% of their earlier light.** They dimmed in the month of the stop or later, so the lights confirm a stop but do not warn of it. Before start-ups the lights grew for months.

## What we did

We used NASA's monthly night-light averages within 5 km of nine mines, less the background 10 to 20 km away. The rule was [committed](https://github.com/drksci/romper/blob/main/scripts/night_lights.py) before any light was read. It compares months 2 to 7 before each event with months 2 to 7 after. Half the light or less is a stop, and double or more is a start.

| Mine | Event | Before | After | Change | Result |
|---|---|---|---|---|---|
| Bald Hill | Stop | 883 | 236 | x0.27 | **Found** |
| Dalgaranga | Stop | 333 | 63 | x0.19 | **Found**, missed by dam water |
| Savannah | Stop | 141 | 18 | x0.12 | **Found**, missed by dam water |
| Ngungaju | Stop | 3,214 | 3,462 | x1.08 | Missed. Pilgangoora next door stayed lit |
| Karlawinda | Start | 23 | 232 | x10.2 | **Found** |
| King of the Hills | Start | 50 | 948 | x19.0 | **Found** |
| Gruyere | Start | 256 | 668 | x2.6 | **Found** |
| Bellevue | Start | 158 | 292 | x1.85 | Missed, just under the limit |
| Kathleen Valley | Start | 819 | 1,271 | x1.55 | Missed. Already bright while being built |

Light is a sum of radiance and only means something compared with the same mine.

## Were there false alarms?

The rule also compared two periods before each event. None of the four stops raised a false alarm. **Four of the five starts did,** because building work and the camp light up well before the plant runs. So brighter lights mean a mine is being built or is ramping up, not that it has started.

## Timing

- **Stops:** Dalgaranga fell from 337 in October 2022 to 219 in November, the month it stopped, and 68 in December. Bald Hill took three months to fall by two thirds. Savannah stayed lit until March, two months after its stop was announced. None dimmed clearly before the news.
- **Starts:** King of the Hills went from 53 in January 2022 to 516 in April, before first ore in May. Gruyere rose by two thirds in May 2019, before first gold on 30 June.

## Limits

- Nine events is few, and all are at setup mines.
- Steady years have not been scored, so we do not know the false alarm rate the [test plan](test-plan.md) asks for.
- Monthly averages hide the exact day. Nightly data exists.
- Mines close together cannot be told apart.
