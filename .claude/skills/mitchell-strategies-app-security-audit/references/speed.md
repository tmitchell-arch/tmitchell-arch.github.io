# Speed: S1 to S8

An app can be secure and reliable and still feel broken because it's slow. AI builders write code that works, not code that's fast, unless you ask. Run these for any app with users and a database or API. Mark N/A for a static site with no data.

S1 to S5 come from Deepak (@deepakautomates), "Your vibe-coded app isn't slow because of Claude. It's slow because you never asked it to be fast." S6 to S8 fill the gaps those five leave.

**Measure before and after every fix.** Without numbers you don't know if the fix helped. Use:
- **Pages:** Chrome DevTools Lighthouse, or PageSpeed Insights for a live URL. Targets (Google's Core Web Vitals): main content shows in under 2.5 seconds (LCP), the screen responds to a tap in under 200 ms (INP), and nothing jumps around while loading (CLS under 0.1). Test on mobile with throttling, not just your laptop.
- **Database:** count queries per page load (turn on query logging: Prisma `log: ['query']`, Django Debug Toolbar, Supabase Query Performance report). Use `EXPLAIN ANALYZE` on slow queries.
- **API:** the time each request takes in the DevTools Network tab.

Speed fixes must never weaken security. Each check below notes the trap.

---

## S1. One page makes a hundred database calls (N+1 queries)
**What breaks:** the page loads a list, then runs one more query per item (each post's author, each order's items). Fine with 5 rows on your laptop. Seconds of waiting with 500 rows in production.
**Look for:** a database call inside a loop or inside `.map(async ...)`, including `Promise.all(items.map(i => db...))`, which is still one query per item. ORM lazy loading in templates (Django `{{ post.author.name }}` in a loop, Rails `post.author`).
**Fix:** fetch everything in one or two queries. Use a join or include: Prisma `include`, Supabase `select('id, title, author:profiles(id, name, avatar_url)')` (list only the public columns, so a join never drags private fields like email or phone into the page), Django `select_related`/`prefetch_related`, Rails `includes`. Or collect the IDs and run one `where id in (...)` query.
**Test:** load the page with 50+ rows and count the queries. The count must stay flat as rows grow (e.g. 2 queries for 50 rows, still 2 for 500).

## S2. Searching and sorting without indexes
**What breaks:** every search, filter or sort reads the whole table. Fast at 1,000 rows, painfully slow at 1 million.
**Look for:** columns used in `where`, `order by`, joins and RLS policies (`auth.uid() = user_id`) with no index. Postgres does **not** index foreign keys for you.
**Fix:** add an index for each column you filter, sort or join on (`create index on orders (user_id);`), and a composite index when you filter and sort together (`(user_id, created_at desc)`). Index the columns RLS policies check. Don't index everything: each index slows writes. Supabase's Index Advisor and Performance Advisor suggest the ones you're missing.
**Test:** run `EXPLAIN ANALYZE` on the main queries with realistic data. Look for `Index Scan`, not `Seq Scan` on big tables.

## S3. Fetching data that rarely changes on every request
**What breaks:** settings, menus, categories, pricing and feature flags get re-fetched on every page load. Wasted time and wasted database load.
**Look for:** the same read-only query on every request or every screen.
**Fix:** cache it. On the server: framework caching (Next.js `revalidate`/`unstable_cache`, Redis, in-memory with a short expiry). In the browser: React Query/SWR with a `staleTime`, cleared on logout so the next person on a shared device doesn't see the last user's data. Static assets get long cache headers with hashed file names. Clear the cache when the data changes.
**Security trap:** **never cache anything per-user in a shared cache.** A cached response with one user's data can be served to the next user. Cache keys must include the user, or only cache public data. Never let a CDN cache responses that set cookies or depend on login (see A12, cache poisoning).
**Test:** load the page twice. The second load doesn't hit the database for cached data. Then log in as two different users and confirm neither sees the other's data.

## S4. Loading every image up front
**What breaks:** the page downloads every image, including ones far below the fold, before the user can do anything. Mobile data and slow networks suffer most.
**Look for:** `<img>` tags with no `loading="lazy"` below the fold; long lists or galleries rendered all at once.
**Fix:** `loading="lazy"` on images below the fold. **Don't** lazy-load the main image at the top (the hero): that makes the page slower. Give it `fetchpriority="high"` instead. Next.js `<Image>` lazy-loads by default; mark the hero `priority`. Always set `width` and `height` so the layout doesn't jump. For long lists, paginate or virtualize (S6).
**Test:** open DevTools → Network → Img, load the page without scrolling. Only the visible images download. Scroll, and the rest load as they come into view.

## S5. Every tap waits for the server (no optimistic UI)
**What breaks:** the user taps like, check-off or save and nothing happens for half a second. It feels broken, so they tap again (see R6, double submits).
**Look for:** buttons whose result only appears after the server responds, for small, likely-to-succeed actions.
**Fix:** update the screen right away, send the request in the background, and **roll back with a clear message if it fails.** React Query `onMutate`/`onError`, SWR `optimisticData`, React `useOptimistic`.
**Trap:** only for safe, reversible actions (likes, toggles, reordering, renaming). **Never** for payments, deletes that can't be undone, or anything where showing success that didn't happen causes harm. Those show a pending state and wait.
**Test:** set DevTools to Slow 3G and tap the action. The screen updates instantly. Then block the API URL and tap again: the change rolls back and the user is told.

## S6. Loading the whole table at once
**What breaks:** a list fetches every row (all orders, all messages). Works in testing, times out when there are 50,000.
**Look for:** list queries with no limit: Supabase `.select()` without `.range()`/`.limit()`, Prisma `findMany()` without `take`, SQL with no `LIMIT`, APIs that return everything.
**Fix:** paginate every list (cursor-based for feeds, `limit`/`offset` for tables). Cap page size on the server so a user can't request 1 million rows. Select only the columns you need, not `*`.
**Test:** seed 10,000+ rows. Lists load one page at a time, and a request for `?limit=1000000` gets capped.

## S7. Huge images and files
**What breaks:** a 4 MB photo used as a 300-pixel thumbnail. The page is heavy and slow on phones.
**Look for:** images over ~300 KB in the served folders; user uploads shown at original size.
**Fix:** resize and compress (WebP or AVIF). Serve sizes that fit the screen (`srcset`, Next.js `<Image>`, Cloudinary/Supabase image transforms). Re-saving uploads on the server (check 12) is the right moment to make a thumbnail too.
**Test:** Lighthouse "Properly size images" and "Serve images in modern formats" pass. Total page weight on mobile is reasonable (aim under ~2 MB).

## S8. Too much JavaScript on first load
**What breaks:** the browser downloads and runs a huge bundle before the page responds. Phones stall.
**Look for:** big libraries imported for small jobs (all of lodash, moment.js, a full icon set), heavy components (charts, editors, maps) loaded on pages that don't show them.
**Fix:** import only what you use (`lodash/debounce`, not `lodash`). Load heavy components on demand (`next/dynamic`, `React.lazy`). Check the bundle with `npx @next/bundle-analyzer` or `npx vite-bundle-visualizer` (ask before running npx). Remove unused dependencies.
**Test:** Lighthouse "Reduce unused JavaScript" passes, and the main page's JavaScript is a reasonable size on mobile (aim under ~300 KB compressed).
