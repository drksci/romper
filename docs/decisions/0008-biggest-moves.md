# 8. What caused the biggest share moves

**Status:** accepted, 30 December 2026. Written before any price was read for these companies.

**Question:** when a company that depends on one mine has a large share move, how often was the cause a physical event at the site that began before it was announced?

## Rules

1. **Companies:** the 12 in `data/truth/biggest_moves_companies.csv`: six producers and six building or starting up. A company with fewer than 100 days of prices in the last year is replaced by the next that passed. For producers the first reserve is CMM.
2. **Days:** each company's five largest moves over two sessions, up or down, against its peer. The peer is NST for gold and BHP otherwise. Moves may not overlap. Five other days are drawn at random with a fixed seed.
3. **Blind coding:** the reader is given shuffled dates only, not the size of the move or which days are random. Each day is coded from that day's ASX announcement: A site event, B output, grade or cost result, C guidance change, D corporate or drilling, E no company news.
4. **Onset:** for each A, the date the event began, as stated in the announcement.
5. **Second reading:** a stronger model recodes 15 random days. More than two disagreements means it recodes them all.
6. **Main measure:** the share of the largest moves coded A that began at least five sessions before the announcement.

| Grade | Share of largest moves |
|---|---|
| Proven | 25% or more, and at least double the share on random days |
| Promising | 10% to 24%, which earns one retest |
| Not shown | Under 10%, or fewer than 50 days coded |

With 60 moves the error is about 11 points either way. The days are chosen by their outcome, so this sizes the prize and cannot show that a trade would win.

**Known limits:** several companies were close calls, and some owners were matched to mines from memory. The people and models choosing the list saw some 2026 headlines in search results.

## Changes

- **Bowen Coking Coal replaced by Capricorn (CMM), 30 December 2026.** Bowen had 132 days of prices, but every one was the same, because its shares were suspended. The rule meant days of trading, so the first reserve takes its place. This was found after the days were first picked and before any was coded. The days were then picked again with the same seed.
- **Capricorn's prices come from Yahoo Finance.** Yahoo's daily returns matched EODHD's for 12 of the 13 companies and peers it carries. The exception, 29Metals, differed on two days.
- **29Metals, sessions of 15 and 16 January 2026:** the two sources adjust a share issue on different days, so the size of that move is uncertain. It stays in and is flagged.
