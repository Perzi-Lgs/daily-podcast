---
title: Tech watch
tools:
  - WebFetch
---
Report the most relevant tech news on the subjects in settings.subjects.

For each subject, fetch these two searches, with the subject URL-encoded:
- `https://news.google.com/rss/search?q=<subject>+when:3d&hl=en-US&gl=US&ceid=US:en`
- `https://hn.algolia.com/api/v1/search?query=<subject>&tags=story&numericFilters=created_at_i><window start unix timestamp>`

Then fetch the primary source of the items that matter, such as release notes, an official blog, a changelog, or a security advisory. Keep news published in the window. When the window is shorter than three days, accept news from the last three days.

Give 3 to 8 items in total, and drop a subject with no real news. Give version numbers and publication dates. Say in one sentence what each item changes for a working engineer.
