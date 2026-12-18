# article-feeder, retired 19 December 2026

This workflow posted every new article from the .xyz blog network to the Telegram channel
https://t.me/plainenglishguides. It is switched off. Nothing else changed: the channel and its
143 posts are still there, the Telegram account is still open, and nothing published was removed.

## Why it was retired

The owner's rule was to retire the channel if it still had no audience after two weeks. It did not.

Numbers at retirement, read from the channel's own public page (t.me/s/plainenglishguides):

- 143 posts, 5 to 18 December
- 3 subscribers
- 318 views in total, 2.2 per post
- first ten posts: 3 views each; last ten posts: 1 view each
- best post ever: 4 views

One view per post on a channel with three subscribers is what a single reader looks like. The
trend was down, not flat.

The posting machinery was not the failure. The schedule ran, delivery worked, and the filter
eventually posted articles only. The channel had no way to find readers: nothing in the network
can send a stranger to a Telegram channel, and the channel itself has no discovery surface beyond
people already looking for it. That is the same wall the blogs hit. Their crawl stats show refresh
crawls only, no discovery, across every host with data, which means the network has no external
authority anywhere, not just on Telegram. The finding that closes this channel is the crawl
finding, not the channel's own numbers.

## Do not

- Do not delete the posts. The owner's standing rule is that nothing published is ever deleted,
  mistakes included. That includes posts 128 to 143, which are section and archive pages rather
  than articles, published by the filter bug on 18 December before it was fixed.
- Do not close or delete the Telegram channel or its account.
- Do not read the owner's chats. The channel was created from his personal Telegram account; the
  bot is an admin with Post Messages only.

## How to turn it back on

GitHub, Actions, the "Feed" workflow, "Enable workflow". That is the whole switch.

- `TELEGRAM_TOKEN` is still set as a repository secret.
- `state.json` still holds all 909 fleet URLs, so a re-enabled feeder posts only genuinely new
  articles, not the backlog.
- `feed.yml` is untouched by the retirement.

## What the filter does now

`is_article()` posts article pages only. It blocks `/topic/`, `/topics/`, `/archive/`,
`/articles/`, `/category/`, `/tag/`, `/page/`, the legal and static pages, homepages, `/search/`,
and every page on the calculator hosts (bmi, base64, currency and the rest).

Measured against the whole fleet on 18 December: 909 URLs across 53 hosts, of which 372 are
articles and pass. Sections 158, tool pages 190, legal 112, homepages 53, article indexes 19,
archive 4, `/search/` 1 all fail.

The fleet enumeration is the test that matters. An earlier version of this filter was checked
against five hand-picked pages and passed, then published fifteen section and archive pages
overnight. Run it against every URL in every sitemap, not a sample.
