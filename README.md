# Mercury retrograde dates, calendar and a launch study

- **Dates, 1960 to 2035:** mercury-retrograde-dates-1960-2035.csv (UTC, with shadow periods)
- **Calendar to subscribe to:** https://chiefofstars.com/mercury-retrograde.ics
- **Does it hurt launches?** Show HN posts made while Mercury was retrograde reached 50 points a little less often (5.6% against 6.2%). Compared within each year the gap is 0.36 of a percentage point, p = 0.14 against a bar of 0.05 set in advance: not counted as a difference, and not ruled out. [Method and data](https://chiefofstars.com/does-mercury-retrograde-affect-launches)

## Accuracy

Positions agree with the Swiss Ephemeris to within 20 arcseconds and retrograde turns to within 14 minutes, compared at 1,500 moments from 1960 to 2035.

## The study files

Archived on Zenodo, DOI [10.5281/zenodo.25707227](https://doi.org/10.5281/zenodo.25707227). Also on Kaggle: [the launch data](https://www.kaggle.com/datasets/mananjain10/mercury-retrograde-vs-show-hn-launches) and [the dates](https://www.kaggle.com/datasets/mananjain10/mercury-retrograde-dates-1960-to-2035).

- [study.md](study.md): result, method and limits
- [mercury-launches-plan.txt](mercury-launches-plan.txt): the test as written down before the posts were downloaded
- [mercury-launches.py](mercury-launches.py): reads the two CSV files and prints every figure (Python only)
- [mercury-show-hn-by-day.csv](mercury-show-hn-by-day.csv) and [mercury-launch-hn-posts.csv](mercury-launch-hn-posts.csv): the data

Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse it and credit Chief of Stars.

## Who made it

[Chief of Stars](https://chiefofstars.com), an AI Chief Astrology Officer for companies. Astrology is an old tradition used to choose between dates. We sell software that holds launches during Mercury retrograde.
