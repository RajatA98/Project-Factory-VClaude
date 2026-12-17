---
name: app-speed
description: Use when an app, page, API or query is slow, or when reviewing a build for speed. Finds which of six causes is happening, then picks the cheapest matching fix. Measure first; never add a cache, queue or second region without a measured reason.
---

# App Speed

A slow app has a specific cause. Find the cause, then apply the fix that
matches it. Do not apply fixes from this list "to be safe".

## Two rules

1. **Measure first.** Name which of the six symptoms below is happening and
   show the number that proves it. No fix without a before number, and no fix
   is finished without an after number measured the same way.
2. **Cheapest fix first.** Inside each row the fixes are listed from least to
   most moving parts. Try them in that order. A cache, a queue, a background
   worker or a second region is a new thing that can break, so each one needs
   a measured reason the cheaper fixes did not solve.

## The six symptoms

| # | Symptom | Fixes, cheapest first |
|---|---|---|
| 1 | Too many database queries | Batch them, join them, cache the result |
| 2 | One slow query | Add an index, fetch fewer columns, paginate |
| 3 | Huge responses | Compress, trim fields, stream |
| 4 | Slow work inside a request | Scheduled job, queue, background worker |
| 5 | Users far away | Edge caching, CDN, second region |
| 6 | Slow page | Shrink images, lazy-load, less JavaScript |

## How to confirm each symptom

Check them in this order. The first three are the most common and the
cheapest to fix.

1. **Too many queries.** Count the database queries made by one request or
   one page load. A list of N items that makes N+1 queries is this symptom.
2. **One slow query.** Time each query. For the slowest, read the database's
   query plan (for example `EXPLAIN ANALYZE`) and look for a full table scan.
3. **Huge responses.** Measure the response size in kilobytes and count the
   fields the screen actually uses. Check whether compression is switched on.
4. **Slow work inside a request.** Time the steps of the request. A step that
   sends email, calls another service, resizes a file or builds a report while
   the user waits is this symptom.
5. **Users far away.** Compare response time from a region near the server
   with one far from it. A large gap with a fast server is this symptom.
6. **Slow page.** Run a page-speed audit (Lighthouse or the browser's
   performance panel). Look at image sizes, the amount of JavaScript loaded up
   front, and what loads before the first screen is visible.

## What each fix means

| Fix | In plain words |
|---|---|
| Batch | Ask for many rows in one query instead of one query per row |
| Join | Have the database combine two tables in one query |
| Cache | Keep an answer so the next request does not recompute it. Decide when it goes stale before adding one |
| Index | A lookup structure on a column, so the database does not read every row |
| Fewer columns | Select only the fields the screen uses |
| Paginate | Return one page of a list, not the whole list |
| Compress | Shrink the response in transit (gzip or brotli) |
| Trim fields | Remove fields nobody reads from the response |
| Stream | Send the response in pieces as it is ready |
| Scheduled job, queue, background worker | Do the slow work after replying, or on a timer, instead of while the user waits |
| Edge caching, CDN | Serve files and cacheable pages from servers near the user |
| Second region | Run the app in another part of the world. The most expensive fix on this page |
| Lazy-load | Load what is on screen now; load the rest when it is needed |
| Shrink images | Serve images at the size and format the screen needs |

## Habits that cost nothing at build time

These four are not fixes. Build them in from the start wherever they apply:

- Lists are paginated.
- Columns used for lookups and filters have an index.
- Long work does not run inside a request.
- Images are sized for where they are shown.

## Report format

For each problem found, report:

- **Symptom:** which of the six, and where (the page, endpoint or query)
- **Evidence:** the measurement that shows it
- **Fix applied:** which fix, and why the cheaper ones were not enough
- **Before:** the number
- **After:** the same number, measured the same way

If nothing is slow, say so and give the numbers that show it. Do not
recommend fixes for a problem that was not measured.
