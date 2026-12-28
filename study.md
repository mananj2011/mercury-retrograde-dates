# Does Mercury retrograde hurt a launch? 209,768 Show HN posts, 2013 to 2026

Chief of Stars, December 2026. https://chiefofstars.com/does-mercury-retrograde-affect-launches

**Competing interest:** we sell software that holds launches during Mercury retrograde.

## Result

Show HN posts made while Mercury was retrograde reached 50 points a little less often (5.6% against 6.2%). Compared within each year the gap is 0.36 of a percentage point, p = 0.14 against a bar of 0.05 set in advance: not counted as a difference, and not ruled out.

| Measure | During retrograde | Other times | Gap within a year | p |
|---|---|---|---|---|
| Share reaching 50 points (main) | 5.6% | 6.2% | -0.36 points | 0.14 |
| Share reaching 10 points | 14.8% | 15.7% | -0.35 points | 0.39 |
| Show HN posts per day | 43.0 | 40.9 | +1.8 | 0.27 |
| Median points of Launch HN posts | 86 | 95 | +4.4 | 0.58 |

The plain totals mix busy and quiet years. The test uses the gap within a year.

## Data

Every Show HN post from 1 January 2013 to 30 November 2026 that the public Hacker News Search API returned on 28 December 2026: 209,768 posts, 42,274 of them during retrograde. 1,166 Launch HN posts. 5,082 days, 982 of them retrograde, in 44 separate periods. "During" means Mercury is retrograde at 12:00 UTC on the day of the post.

## Method

The difference is worked out inside each calendar year, then averaged, weighting each year by its retrograde posts (by retrograde days for posts per day). To check for luck, the whole retrograde calendar was slid along by every whole number of days from 30 to the number of days in the whole range minus 30, giving 5,023 fake calendars. p is the share of fake calendars with a gap at least as large in either direction.

The question, measures, method and bar were written down before the posts were downloaded (mercury-launches-plan.txt). No outside body holds a copy, so that order rests on our word.

## Limits

- Not seeing a gap is not the same as there being none. A gap had to reach about 0.45 of a percentage point to pass. A real gap of that size would pass about half the time (54%), and one of 0.7 about four times in five (79%).
- A simpler test that treats every post as independent gives p = 0.005. It is misled by change inside each year: in 2025 the share reaching 50 points fell from 5.8% in the first quarter to 3.2% in the last. The same simple test run within each month gives a gap of 0.24 and p = 0.145. Neither of these two was planned.
- The Launch HN median leans high by chance alone: fake calendars average +4.5. 210 of those posts do not have "YC" as a word in the title. On the other 956 the gap is -4.8 points (p = 0.62). This split was not planned.
- Show HN is one kind of launch, and points are not sales or users.
- Posts missing from the public search are missing here. It has none for 6 January 2014.
- This tests one rule. It does not test the rest of electional astrology.

## Redo it

mercury-launches.py needs only Python. It reads the two CSV files beside it and prints the figures.
