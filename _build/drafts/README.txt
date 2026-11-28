DRAFT PAGES, NOT IN THE REGISTRY, NOT BUILT, NOT LINKED, NOT IN THE SITEMAP.
Jekyll never serves an underscore folder, so nothing here can publish.

patios-hardscape.html (2026-11-28 fleet SEO fix pack). Pulled from the build after
Codex R2 B2: Halo v2 100/120 = NEEDS WORK (no named mechanism, 74.0% prospect pronouns).
To publish: fix the copy to SHIP, get John's OK, then
  1. git mv _build/drafts/patios-hardscape.html _build/content/
  2. registry.py, before the blog posts:
     dict(slug="patios-hardscape",
          service=("Patio and Hardscape Construction", "Hardscape construction"),
          title="Patios &amp; Hardscape Vernon BC | Paths, Steps, Pool Decks | Creative Edge",
          desc="Patios, paths, steps and pool decks built from the base up with the drainage planned, so they stay flat. Vernon and the North Okanagan. Free design consult."),
  3. build.py: SERVICE_LINKS ("patios-hardscape.html", "Patios &amp; hardscape") and
     CRUMB_PARENT "patios-hardscape": "services"
  4. re-add the links: services.html "Built work" card, outdoor-living.html "Planning one
     piece first?" line, retaining-walls.html step 4 "patio" link.
  5. add "patios-hardscape" to PAGE_LABELS in the Railway handler (see fixpacks patch).
