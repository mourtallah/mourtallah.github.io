---
title: "global wealth and longevity || justin murphy made me a data scientist"
date: 2021-01-01
description: "Visualizing GDP per capita and life expectancy across continents in 1952 and 2007 using R, tidyverse, and Gapminder."
tags: ["r", "data-viz", "statistics"]
---

<figure class="centered-media">
  <img src="/images/global-wealth-chart.png" alt="Longevity and Wealth Across Time and Space — Gapminder scatter plot with linear trend lines faceted by continent and year (1952 and 2007)" />
</figure>

```r
require(tidyverse)
require(gapminder)

filter(gapminder, year %in% c(1952, 2007)) %>% # Include only observations from 1952 and 2007
  ggplot(aes(log(gdpPercap), lifeExp, col = continent)) + # Wealth & longevity, colored by continent
  geom_point() + # Use points or dots to illustrate the data
  geom_smooth(method = "lm") + # Add a line of best fit
  facet_grid(continent ~ year) + # Make separate panels or facets for each continent year
  labs(
    colour = "Continent", # Clean things up for publication quality
    x = "GDP Per Capita (logarithm)",
    y = "Life Expectancy",
    title = "Longevity and Wealth Across Time and Space",
    subtitle = "Summarize your key insight here",
    caption = "Data from Gapminder, inspiration from Justin Murphy's free course Data Blogging with R."
  )
```
