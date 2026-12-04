#!/usr/bin/env python3
"""
Creative Edge Outdoor Living — static site generator.

BRAND (locked 2026-08-07). The business trades as CREATIVE EDGE with the
descriptor OUTDOOR LIVING. "Landscaping" is OUT of the brand name: headers,
footers, titles, meta, alt text. It stays only as a lowercase word describing
a service ("landscape design", "commercial landscaping"), because that is what
the work is and what people search.

Two things deliberately keep the old string and must NOT be "fixed":
  1. the LEGAL ENTITY, "Creative Edge Landscaping Ltd." — the company was not
     renamed at the BC registry, so the copyright notice, the terms page and
     the privacy page name the entity that actually holds the rights and the
     obligations. schema legalName follows the same rule.
  2. the LEGAL ENTITY stays even though the DOMAIN moved to
     creativeedgeoutdoorliving.ca on 2026-08 (full migration, runbook in the
     client dir). The old domain 301s here forever.

WHY THIS EXISTS
---------------
The site is 17+ plain HTML pages sharing one header, one nav, one footer and
12.8KB of CSS. Hand-maintaining that means a nav change is 17 edits and one of
them gets missed. This script owns the shared chrome; page bodies live in
build/content/<slug>.html and are pure HTML with no template syntax.

THE OWNERSHIP PROMISE IS PRESERVED. Output is plain HTML + one plain CSS file.
It renders anywhere, with or without this script. Blaine can take the folder and
host it on anything. The generator is a convenience for us, never a dependency
for him. Do not introduce a runtime build step, a JS framework, or a CDN.

USAGE:  python3 build.py          # writes every page to the site root
        python3 build.py --check  # verify only, exit 1 on drift
"""
import datetime
import hashlib
import os
import pathlib
import re
import html
import json
import subprocess
import sys
from zoneinfo import ZoneInfo

# ⛔ PATHS, changed 2026-09-04. The build source now lives in _build/ and this
# file sits inside it, so ROOT must climb one level to reach the repo root that
# GitHub Pages actually publishes. WHY IT MOVED: registry.py was being served
# publicly at creativeedgeoutdoorliving.ca/registry.py, exposing Apex's internal
# build notes on the client's own domain. The old guard was `exclude: [build]`
# in _config.yml, which only ever protected files somebody remembered to name -
# build.py was caught by prefix luck, registry.py never was. Jekyll ignores ANY
# directory starting with an underscore, so everything under _build/ is now
# unpublishable by convention rather than by a list that needs maintaining.
# ⛔ Do not move build source back to the repo root.
ROOT = pathlib.Path(__file__).parent.parent   # repo root = what Pages serves
SRC = pathlib.Path(__file__).parent           # _build/, never published
CONTENT = SRC / "content"

# PUBLISH DATES (added 2026-10-15, the weekly blog engine). A registry entry
# with date="YYYY-MM-DD" exists on the site only from that day on, Vancouver
# time. Staged posts wait in _build/ (Jekyll never serves an underscore folder)
# and .github/workflows/weekly-blog.yml rebuilds every Monday morning: that
# rebuild IS the publish. BUILD_DATE=YYYY-MM-DD overrides "today" for previews.
TODAY = os.environ.get("BUILD_DATE") or \
    datetime.datetime.now(ZoneInfo("America/Vancouver")).date().isoformat()


def is_live(spec):
    return spec.get("date", "0000-00-00") <= TODAY


def content_lastmod(slug):
    """Last COMMIT date of a page's content source, never the build date. A
    build touches every file, so the build date would claim every page changed
    on every run, and Google learns to ignore a lastmod that always moves.
    Uncommitted / untracked -> None."""
    try:
        r = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--",
             f"_build/content/{slug}.html"],
            capture_output=True, text=True, timeout=20)
        d = r.stdout.strip()
        return d if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else None
    except Exception:
        return None


def asset(rel):
    """Append a content hash so a changed stylesheet is never served stale.

    GitHub Pages sends cache-control: max-age=600 on css/site.css, and browsers
    routinely hold it longer. Because the filename never changes, a CSS edit can
    leave a returning visitor on the OLD stylesheet with the NEW markup — which
    is exactly how the About stat cards rendered as bare unstyled text for John
    on 2026-07-31 while the live file was already correct. The hash changes
    whenever the file does, so the browser is forced to refetch.
    """
    f = ROOT / rel
    h = hashlib.sha1(f.read_bytes()).hexdigest()[:10] if f.exists() else "dev"
    return f"{rel}?v={h}"

PHONE_HREF = "+12508126112"
PHONE_TEXT = "(250) 812 6112"
IG = "https://www.instagram.com/creative_edge_landscaping_/"
# Facebook page 404732346210130 (the page CE's Meta ads run from, client record
# meta.page_id). [v 2026-11-28 curl: facebook.com/404732346210130 301 ->
# facebook.com/CreativeEdgeLandscaping/, which returns 200]. Added to sameAs on
# the 2026-11-28 fleet SEO audit (audit_sites.md section 4 item 6).
FB = "https://www.facebook.com/CreativeEdgeLandscaping/"

# ⛔ STAGING FLAG — flip to False AT THE DOMAIN CUTOVER, the same minute you
# delete robots.txt. Leave it True and the real site launches invisible.
#
# WHY IT EXISTS (found live 2026-08-05): this repo's robots.txt is never read.
# A crawler only reads robots.txt at the HOST ROOT, and
# https://johnacq.github.io/robots.txt is a 404 — a GitHub Pages *project*
# repo cannot serve one. So while these pages sat on the staging URL with the
# default index,follow they were fully crawlable: a complete duplicate of
# creativeedgelandscaping.ca on someone else's domain. The meta tag below is
# the only thing that actually blocks it. Do not trust the robots.txt file.
STAGING = False

# The 8 core towns, plus Kamloops, Kelowna and Penticton added 2026-09-29 on
# JOHN'S EXPLICIT OVERRIDE of the Jul 29 territory lock (asked with the lock quoted:
# Kelowna and Penticton are KDT's under okanagan_territory_lock_kdt_creative_edge_jul29,
# and one-trade-per-town is a public term; John chose "Override the lock", loop L1505).
# Matches Brad's red line. Peachland stays out. Do not change without John.
TOWNS = ["Vernon", "Coldstream", "Lavington", "Armstrong",
         "Enderby", "Lumby", "Salmon Arm", "Sicamous",
         "Kamloops", "Kelowna", "Penticton"]

# SCHEMA_TOWNS (2026-11-28, Codex R1 S2): schema areaServed must match the LIVE
# GBP serviceArea, which reads Vernon, Coldstream, Lavington, Armstrong, Enderby,
# Lumby, Salmon Arm, Sicamous, Kelowna [v 2026-11-28 owner API HTTP 200, saved at
# ~/.claude/apex/challenges/2026-11-28_092759_creative_edge/creative_edge_gbp_live.json].
# Kamloops + Penticton stay on the form and in FAQ copy (TOWNS, John's L1505
# override) but are out of schema until the GBP lists them. Change both together.
SCHEMA_TOWNS = ["Vernon", "Coldstream", "Lavington", "Armstrong",
                "Enderby", "Lumby", "Salmon Arm", "Sicamous", "Kelowna"]

# Nav is the source of truth for site structure. Order matches his old site's
# nav, with Commercial added. Mobile nav is a horizontal scroller, so the extra
# tab costs nothing.
NAV = [
    ("index.html",          "Home"),
    ("about.html",          "About"),
    ("services.html",       "Services"),
    ("pools.html",          "Pools &amp; Spas"),
    ("design.html",         "Design"),
    ("our-work.html",       "Our Work"),
    ("commercial.html",     "Commercial"),
    ("blog.html",           "Blog"),
    ("contact.html",        "Contact"),
]

# Service pages, for the footer services row (added 2026-11-28). Not the top nav:
# the nav stays the old site's 8 tabs + Commercial.
SERVICE_LINKS = [
    ("pools.html",            "Pools, spas &amp; cold plunges"),
    ("retaining-walls.html",  "Retaining walls"),
    ("outdoor-living.html",   "Outdoor living"),
    ("outdoor-kitchens.html", "Outdoor kitchens"),
    ("patios-hardscape.html", "Patios &amp; hardscape"),
    ("landscape-lighting.html", "Landscape lighting"),
    ("planting.html",         "Planting"),
    ("landscaping-coldstream.html", "Coldstream landscaping"),
    ("pools-kelowna.html",    "Kelowna pools"),
    ("design.html",           "Landscape design"),
    ("commercial.html",       "Commercial"),
]

# Canonical host for structured data. NON-www deliberately: the live server
# 301s www -> apex today, so www would name a URL that redirects. Schema @id is
# an identity, so it must be the URL that actually resolves after cutover.
CANONICAL = "https://creativeedgeoutdoorliving.ca"

# Legal name from the footer/privacy page; `name` is the real-world trading name
# that must match GBP EXACTLY (playbook 03: one canonical NAP everywhere).
# ⚠️ OPEN AS OF 2026-08-07: `name` now carries the locked new brand, but the GBP
# business title still reads "Creative Edge Landscaping". Until GBP is retitled
# the two disagree, which is why `alternateName` keeps the old string here — it
# lets Google reconcile the two names instead of seeing an unrelated business.
# Retitling GBP is an N6.3 change and belongs to the local-SEO pass, not to this
# file. Delete alternateName once GBP has been retitled and has settled.
# ⛔ NO aggregateRating here, ever. Both his GBP listings have ZERO reviews —
# a rating in schema with nothing behind it is fabricated markup and a Google
# structured-data penalty. It goes in when real reviews exist, not before.
# ADDRESS (changed 2026-11-04): Brad asked for the office to show publicly
# (email 'Address change', Gmail 1a1a4028f894390d). Unit 2 is upstairs in their
# office building, a boardroom where customers come for meetings, so GBP was
# switched to CUSTOMER_AND_BUSINESS_LOCATION with storefrontAddress 609
# Kalamalka Lake Rd, Unit 2 [v 2026-11-04 14:40Z Business Information API PATCH
# 200]. Schema must match GBP: if the GBP address changes, change it here too.
# ⛔ There is NO schema.org "LandscapingBusiness" type (schema.org/LandscapingBusiness
# is a 404, checked 2026-10-07). LocalBusiness + HomeAndConstructionBusiness is the
# correct, valid pair. Do not "upgrade" it to an invented type.
#
# HOURS + MAP are copied from the LIVE managed GBP, locations/10351585789769486524
# [v 2026-10-07 Business Information API: regularHours Mon-Fri 08:00-17:00,
# metadata.mapsUri cid=12302154222517633781]. Schema must agree with GBP, so if the
# GBP hours change, change OPENING_DAYS/HOURS here in the same session.
GBP_MAPS_URI = "https://maps.google.com/maps?cid=12302154222517633781"
OPENING_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
OPENING_HOURS = ("08:00", "17:00")


def towns_json(towns=None):
    return ",".join('{"@type":"City","name":"%s"}' % t for t in (towns or SCHEMA_TOWNS))


def business_schema():
    days = ",".join(f'"{d}"' for d in OPENING_DAYS)
    return (
        '{"@type":["LocalBusiness","HomeAndConstructionBusiness"],'
        f'"@id":"{CANONICAL}/#business",'
        '"name":"Creative Edge Outdoor Living",'
        '"alternateName":"Creative Edge Landscaping",'
        '"legalName":"Creative Edge Landscaping Ltd.",'
        f'"url":"{CANONICAL}/",'
        f'"telephone":"+1{PHONE_HREF.lstrip("+1")}",'
        f'"image":"{CANONICAL}/img/ce-lockup-1200.png",'
        f'"logo":"{CANONICAL}/img/ce-lockup-1200.png",'
        '"address":{"@type":"PostalAddress",'
        # addressLines exactly as the GBP stores them: "609 Kalamalka Lake Rd" /
        # "Unit 2" (2026-11-04 PATCH, client record). Order and abbreviation
        # now match the profile character for character (2026-11-28 audit).
        '"streetAddress":"609 Kalamalka Lake Rd, Unit 2","addressLocality":"Vernon",'
        '"addressRegion":"BC","postalCode":"V1T 7M4","addressCountry":"CA"},'
        '"geo":{"@type":"GeoCoordinates","latitude":50.2451592,"longitude":-119.2646926},'
        f'"areaServed":[{towns_json()}],'
        '"openingHoursSpecification":[{"@type":"OpeningHoursSpecification",'
        f'"dayOfWeek":[{days}],"opens":"{OPENING_HOURS[0]}","closes":"{OPENING_HOURS[1]}"}}],'
        f'"hasMap":"{GBP_MAPS_URI}",'
        '"founder":{"@type":"Person","name":"Blaine Cusack"},'
        # sameAs = every profile that IS this business: the GBP (same cid as
        # hasMap), Facebook and Instagram. 2026-11-28 audit: Instagram alone
        # left the GBP unlinked from the site's own entity.
        f'"sameAs":["{GBP_MAPS_URI}","{FB}","{IG}"]}}'
    )


# BREADCRUMBS (added 2026-10-07). Parent of each indexable inner page. Pages not
# listed hang straight off Home. Names come from the nav label or the page's own
# title, so the trail never names something the visitor cannot see.
CRUMB_PARENT = {
    "retaining-walls": "services",
    "outdoor-living": "services",
    "outdoor-kitchens": "services",
    "patios-hardscape": "services",
    "landscape-lighting": "services",
    "planting": "services",
    "landscaping-coldstream": "services",
    "pools-kelowna": "pools",
    "blog-landscape-design-vernon": "blog",
    "blog-immerspa-pools-spas": "blog",
    "blog-spring-garden-refresh": "blog",
    "blog-retaining-walls-why-they-fail": "blog",
    "blog-pool-planning-next-summer": "blog",
}


def crumb_name(slug, title):
    for h, label in NAV:
        if h == f"{slug}.html":
            return html.unescape(label)
    return html.unescape(title.split(" | ")[0]).strip()


def breadcrumb_node(slug, title, titles):
    trail = [("Home", f"{CANONICAL}/")]
    parent = CRUMB_PARENT.get(slug) or ("blog" if slug.startswith("blog-") else None)
    if parent:
        trail.append((crumb_name(parent, titles.get(parent, parent)),
                      f"{CANONICAL}/{parent}.html"))
    trail.append((crumb_name(slug, title), f"{CANONICAL}/{slug}.html"))
    items = ",".join(
        '{"@type":"ListItem","position":%d,"name":%s,"item":"%s"}'
        % (i + 1, json.dumps(n, ensure_ascii=False), u)
        for i, (n, u) in enumerate(trail))
    return ('{"@type":"BreadcrumbList","@id":"%s/%s.html#breadcrumb",'
            '"itemListElement":[%s]}' % (CANONICAL, slug, items))


# ⛔ FAQ schema is GENERATED FROM THE PAGE'S OWN <details> BLOCKS, never authored
# here. Google requires FAQPage markup to describe content the visitor can
# actually see, so deriving it from the rendered content satisfies that by
# construction rather than by promise. If a content file has no <details>, the
# page simply gets no FAQPage node. Never hand-write Q&A copy into this file.
# Added 2026-09-03 (loop L1068): the money pages carried 9 visible Q&As each
# and none of it was marked up, so an AI engine had no citable passage to lift.
def faq_node(slug):
    f = CONTENT / f"{slug}.html"
    if not f.exists():
        return None
    body = f.read_text()
    qas = []
    for m in re.finditer(r"<details[^>]*>(.*?)</details>", body, re.S):
        blk = m.group(1)
        sm = re.search(r"<summary[^>]*>(.*?)</summary>", blk, re.S)
        if not sm:
            continue
        def clean(s):
            s = re.sub(r"<[^>]+>", " ", s)
            return re.sub(r"\s+", " ", html.unescape(s)).strip()
        q = clean(sm.group(1))
        a = clean(re.sub(r"<summary.*?</summary>", "", blk, flags=re.S))
        if q and a:
            qas.append((q, a))
    if not qas:
        return None
    ent = ",".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (json.dumps(q, ensure_ascii=False), json.dumps(a, ensure_ascii=False))
        for q, a in qas)
    return '{"@type":"FAQPage","@id":"%s/%s#faq","mainEntity":[%s]}' % (
        CANONICAL, "" if slug == "index" else f"{slug}.html", ent)


# BlogPosting (added 2026-10-15). Every dated post says what it is, when it
# went live and who published it. author/publisher point at the business @id so
# the posts reinforce the one entity. Headline = the card title (Google cuts
# headlines past 110 chars).
def blogposting_node(slug, title, desc, post):
    url = f"{CANONICAL}/{slug}.html"
    card = post.get("card") or {}
    headline = card.get("title") or html.unescape(title.split(" | ")[0]).strip()
    node = {
        "@type": "BlogPosting", "@id": f"{url}#article",
        "headline": headline[:110], "description": html.unescape(desc),
        "datePublished": post["date"],
        "dateModified": max(post["date"], content_lastmod(slug) or post["date"]),
        "author": {"@id": f"{CANONICAL}/#business"},
        "publisher": {"@id": f"{CANONICAL}/#business"},
        "mainEntityOfPage": {"@id": url}, "inLanguage": "en-CA",
    }
    if card.get("img"):
        node["image"] = f"{CANONICAL}/{card['img']}"
    return json.dumps(node, ensure_ascii=False)


def post_cards(posts):
    """blog.html index cards, newest first (ties keep registry order)."""
    def esc(t):
        return html.escape(t, quote=False).replace('"', "&quot;")
    out = []
    for p in sorted(posts, key=lambda p: p["date"], reverse=True):
        c, href = p["card"], f'{p["slug"]}.html'
        out.append(
            '      <div class="svc">\n'
            f'        <figure class="post-hero" style="margin:0 0 14px"><a href="{href}"><img src="{c["img"]}" width="{c["w"]}" height="{c["h"]}" loading="lazy" alt="{esc(c["alt"])}"></a></figure><div class="t"><a href="{href}">{esc(c["title"])}</a></div>\n'
            f'        <p>{esc(c["excerpt"])}</p>\n'
            f'        <p><a class="go" href="{href}">Read it &rarr;</a></p>\n'
            '      </div>')
    return "\n".join(out)


def schema_block(slug, service, crumbs=None, article=None):
    """One @graph per page: the business, plus a Service node where the page is
    a money service. Service.provider points at the business @id so every page
    reinforces one entity instead of minting nine unrelated businesses.
    2026-10-07: Service.areaServed now carries the same town list as the
    business (it said Vernon only), and indexable inner pages get a
    BreadcrumbList."""
    nodes = [business_schema()]
    if service:
        # Optional 3rd item = this Service's own areaServed (lp-kelowna-pools,
        # 2026-10-22). Two-item tuples keep the full TOWNS list, unchanged.
        name, stype = service[:2]
        areas = service[2] if len(service) > 2 else None
        nodes.append(
            '{"@type":"Service",'
            f'"@id":"{CANONICAL}/{slug}.html#service",'
            f'"name":"{name}","serviceType":"{stype}",'
            f'"provider":{{"@id":"{CANONICAL}/#business"}},'
            f'"areaServed":[{towns_json(areas)}],'
            f'"url":"{CANONICAL}/{slug}.html"}}'
        )
    fq = faq_node(slug)
    if fq:
        nodes.append(fq)
    if crumbs:
        nodes.append(crumbs)
    if article:
        nodes.append(article)
    graph = ",".join(nodes)
    return ('\n<script type="application/ld+json">'
            f'{{"@context":"https://schema.org","@graph":[{graph}]}}'
            '</script>')


TRACKING_NOTE = """<!-- ============================================================
     TRACKING
     Google Ads: account 9265315772, conversion action 7704636228
       "Submit lead form" (primary, one-per-click). Event fires in
       js/site.js on lead submit: send_to AW-18360839838/TmuOCMTW7dkcEJ7dkLNE
     GA4: account "Creative Edge Landscaping", stream 15360314212
       (GA4 stream 15360314212 - created as www.creativeedgelandscaping.ca,
       carries creativeedgeoutdoorliving.ca after the 2026-08 domain migration,
       Phase 2.3 of the runbook), measurement ID G-0YEVFG52V0.
     Meta pixel 872232952291575: OWNED BY BLAINE'S BUSINESS (resolved
       2026-08-15, Events Manager dataset read). Head carries base pixel
       + PageView ONLY. `Lead` fires SERVER-SIDE via Railway CAPI on
       qualified submits — never add fbq('track','Lead') here, it would
       double-fire against the CAPI event.
     ============================================================ -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18360839838"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'AW-18360839838');
gtag('config', 'G-0YEVFG52V0');
</script>
<script>
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,
document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '872232952291575');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none" alt=""
src="https://www.facebook.com/tr?id=872232952291575&ev=PageView&noscript=1"/></noscript>"""


# PAID-LP TRACKING, DEFERRED LIBRARY LOAD (2026-10-22, deliverable 1.5).
# PSI mobile put the LCP (the hero__bg image) at 5.5-8.9s: ~650KB of gtag x2 +
# fbevents + signals config downloaded inside the LCP window. Same tags, same ids,
# same calls as TRACKING_NOTE: the gtag/fbq/clarity STUBS and the queued
# config + PageView run inline exactly as before; only the three library <script>
# tags are injected after window load or on the first interaction, whichever is
# first. The libraries drain their queues on arrival, so PageView, the AW/GA4
# config and the submit-time conversion/generate_lead calls all still fire.
# gclid/wbraid/gbraid/fbclid/utm capture lives in js/site.js and never waited on
# these libraries. Since 2026-12-04 (John: "load tracking after page") every
# generated page uses it, not just lp-*. The interaction triggers are deliberate:
# Chrome stops recording LCP at the first user input, so an input-triggered load
# cannot cost LCP, and it gets the libraries in sooner for an engaged visitor.
# 2026-12-04 PM: in browsers that report largest-contentful-paint, the loader waits
# after load until the main content is ON SCREEN (an LCP entry painted after load,
# or a big image, >=10% of the viewport, already painted), capped at 1s. PSI showed
# patios/planting/coldstream painting NOTHING until 2.4s: setTimeout(go,0) on load
# let the tag scripts' long tasks run before the first frame, so Lighthouse's
# simulation counted them against LCP (8.6-9.4s). Two animation frames was tried
# first and lost the race in 1 of 3 local runs. Browsers without LCP entries keep
# the old on-load start, so they lose nothing (Codex 2026-12-04_143418 B2/S1).
TRACKING_DEFERRED = """<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'AW-18360839838');
gtag('config', 'G-0YEVFG52V0');
!function(f){if(f.fbq)return;var n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[]}(window);
fbq('init', '872232952291575');
fbq('track', 'PageView');
window.clarity=window.clarity||function(){(window.clarity.q=window.clarity.q||[]).push(arguments)};
(function(){
  var done=false;
  function go(){
    if(done)return; done=true;
    ['https://www.googletagmanager.com/gtag/js?id=AW-18360839838',
     'https://connect.facebook.net/en_US/fbevents.js',
     'https://www.clarity.ms/tag/yfo36yu36x'].forEach(function(u){
      var s=document.createElement('script'); s.async=true; s.src=u; document.head.appendChild(s);
    });
  }
  ['pointerdown','keydown','touchstart','scroll'].forEach(function(e){
    window.addEventListener(e,go,{once:true,passive:true});
  });
  function later(){
    var P=window.PerformanceObserver, t0=performance.now(), t, po;
    if(!(P&&P.supportedEntryTypes&&P.supportedEntryTypes.indexOf('largest-contentful-paint')>-1)){setTimeout(go,0);return;}
    function soon(){ clearTimeout(t); if(po)po.disconnect(); setTimeout(go,0); }
    t=setTimeout(go,1000);
    try{
      po=new P(function(l){
        l.getEntries().forEach(function(e){
          if(e.startTime>=t0||(e.element&&e.element.tagName==='IMG'&&e.size>=0.1*innerWidth*innerHeight)) soon();
        });
      });
      po.observe({type:'largest-contentful-paint',buffered:true});
    }catch(_){ soon(); }
  }
  if(document.readyState==='complete'){later();}
  else{window.addEventListener('load',later);}
})();
</script>
<noscript><img height="1" width="1" style="display:none" alt=""
src="https://www.facebook.com/tr?id=872232952291575&ev=PageView&noscript=1"/></noscript>"""

_CLARITY_INLINE = """
<script type="text/javascript">
  (function(c,l,a,r,i,t,y){{
    c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  }})(window, document, "clarity", "script", "yfo36yu36x");
</script>"""


def head(title, desc, robots="index,follow", schema="", canon="", defer_tags=False, display_font=False):
    if display_font and not defer_tags:
        # A0.1 hero on an indexable page (2026-11-28): the fold H1 paints in Bebas
        # Neue, so preload it like the paid LPs do (spec A0.1 font rule).
        return _head(title, desc, robots, schema, canon, display_font=True)
    if defer_tags:
        h = _head(title, desc, robots, schema, canon, display_font=display_font)
        h = h.replace(TRACKING_NOTE, TRACKING_DEFERRED, 1)
        h = h.replace(_CLARITY_INLINE.replace("{{", "{").replace("}}", "}"), "", 1)
        assert TRACKING_DEFERRED in h and "clarity.ms/tag/\"+i" not in h, "deferred tag swap failed"
        return h
    return _head(title, desc, robots, schema, canon)


def _head(title, desc, robots="index,follow", schema="", canon="", display_font=False):
    # Self-hosted fonts (2026-10-23): Inter is preloaded everywhere; Bebas Neue only on the
    # paid LPs, the only pages whose fold uses it (.h-copy:has(.a01-media) h1).
    display_preload = ('\n<link rel="preload" href="fonts/bebas-neue-latin.woff2" as="font" type="font/woff2" crossorigin>' if display_font else "")
    # Single choke point: every page, whatever the registry says, goes noindex
    # while STAGING is on. See the STAGING comment at the top of this file.
    if STAGING:
        robots = "noindex,nofollow"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<link rel="icon" type="image/png" href="img/favicon-64.png">
{TRACKING_NOTE}
<link rel="preload" href="fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>{display_preload}
<link rel="stylesheet" href="{asset('css/site.css')}">{schema}
<script type="text/javascript">
  (function(c,l,a,r,i,t,y){{
    c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  }})(window, document, "clarity", "script", "yfo36yu36x");
</script>
</head>
<body id="top">"""


def header(active, nav=True):
    # Paid landing pages get the logo and phone but NO nav. That is deliberate:
    # a 1:1 attention ratio is the whole point of an LP. Do not "helpfully" add
    # the nav back to an lp-* page.
    navblock = ""
    if nav:
        links = "\n    ".join(
            f'<a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{label}</a>'
            for h, label in NAV
        )
        navblock = f"""
  <nav class="mainnav">
    {links}
  </nav>"""
    # LOCKUP (2026-11-27): img/ce-lockup-white.svg is the client's OFFICIAL logo,
    # converted 1:1 from the Illustrator PDF Brad sent (text outlined, nothing
    # redrawn). Regenerate: python3.11 _build/make_official_logo.py
    # The notes below describe the RETIRED Aug 2026 recreation (ce-wordmark.svg).
    # OLD LOCKUP. img/ce-wordmark.svg = the client's OWN hexagon monogram (extracted
    # from CEL_logo_Vector.ai with build/extract_monogram.py, geometry untouched,
    # fills recoloured to the new brand) + CREATIVE EDGE / OUTDOOR LIVING set in
    # Oswald 700 and converted to paths. No webfont, no FOUT, renders anywhere.
    # Proportions are calibrated against the vehicle wrap: 0.70% mean deviation.
    # Regenerate: python3 build/extract_monogram.py && python3 build/make_wordmark.py
    return f"""<header>
  <a href="index.html"><img class="logo" src="{asset('img/ce-lockup-white.svg')}" width="747" height="155" alt="Creative Edge Outdoor Living"></a>{navblock}
  <a class="tel" href="tel:{PHONE_HREF}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke-width="2"><path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3 19.5 19.5 0 01-6-6 19.8 19.8 0 01-3-8.6A2 2 0 014.1 2h3a2 2 0 012 1.7c.1.9.3 1.8.6 2.6a2 2 0 01-.5 2.1L8 11.5a16 16 0 006 6l1.1-1.1a2 2 0 012.1-.5c.8.3 1.7.5 2.6.6a2 2 0 011.7 2z"/></svg><span>Call </span>{PHONE_TEXT}</a>
</header>"""


def footer(with_nav=True):
    # "Fully insured" is BACKED: Blaine confirmed to John on 2026-07-31 that the
    # policy is current, and is sending the certificate. Restored on that basis.
    # If it ever turns out to be lapsed, this line plus the hero trust chip, the
    # form trust line and the FAQ answer all come straight back out — that is
    # exactly what KDT cost us ("$5M insured" over a 294-day-expired COI).
    cols = "".join(
        f'<a href="{h}">{label}</a><span>·</span>' for h, label in NAV
    ).rstrip("<span>·</span>")
    # SERVICES ROW (2026-11-28 audit): every service page is linked from the
    # footer of every nav page, so no service page depends on one tile to be found.
    svc = "".join(f'<a href="{h}">{label}</a><span>·</span>' for h, label in SERVICE_LINKS
                  ).removesuffix("<span>·</span>")
    navrow = (f'\n  <div class="wrap fl" style="margin-top:12px">{cols}</div>'
              f'\n  <div class="wrap fl" style="margin-top:12px">{svc}</div>'
              if with_nav else "")
    # Row 1 names the BUSINESS, so it carries the trading brand. The copyright
    # line below names the LEGAL ENTITY and keeps "Creative Edge Landscaping
    # Ltd." — that is who actually holds the copyright, and the company was not
    # renamed at the registry. Do not "tidy" the two into one string.
    return f"""<footer>
  <div class="wrap fl">
    <span>Creative Edge Outdoor Living</span><span>·</span><span>Fully insured</span><span>·</span>
    <span>609 Kalamalka Lake Rd, Unit 2, Vernon, BC V1T 7M4</span><span>·</span>
    <span><a href="tel:{PHONE_HREF}">{PHONE_TEXT}</a></span>
  </div>{navrow}
  <div class="wrap fl" style="margin-top:12px">
    <a href="{IG}" rel="noopener">Instagram</a><span>·</span>
    <a href="privacy-policy.html">Privacy Policy</a><span>·</span>
    <a href="terms.html">Terms</a><span>·</span>
    <span>&copy; 2026 Creative Edge Landscaping Ltd.</span>
  </div>
</footer>"""


# ⛔ HTML comments NEVER reach the served page (L1489, 2026-09-11). The content
# sources carry internal notes — held-back testimonials, photo provenance,
# copyright status, dollar figures — and every one of them was shipping inside
# the public HTML of the ad landing pages. Notes stay in _build/content where
# they are useful; the build drops them. Whole-line comments take their line
# with them so the output does not fill with blank lines.
_COMMENT_LINE = re.compile(r"^[ \t]*<!--.*?-->[ \t]*\n?", re.S | re.M)
_COMMENT_INLINE = re.compile(r"<!--.*?-->", re.S)


def strip_comments(html):
    html = _COMMENT_LINE.sub("", html)
    return _COMMENT_INLINE.sub("", html)


def build_page(slug, title, desc, robots="index,follow", nav=True, service=None,
               titles=None, post=None, cards=None):
    body = (CONTENT / f"{slug}.html").read_text()
    if "{{POST_CARDS}}" in body:
        body = body.replace("{{POST_CARDS}}", cards or "")
    crumbs = None
    if titles is not None and slug != "index" and "noindex" not in robots:
        crumbs = breadcrumb_node(slug, title, titles)
    article = blogposting_node(slug, title, desc, post) if post else None
    parts = [
        head(title, desc, robots, schema_block(slug, service, crumbs, article),
             canon=f"{CANONICAL}/" if slug == "index" else f"{CANONICAL}/{slug}.html",
             # 2026-12-04 John ("load tracking after page"): every page, not just lp-*. PSI mobile had
             # patios/planting/walls/coldstream at 8.4-9.0s, LCP image starved by ~640KB of tags.
             defer_tags=True,
             display_font=("a01-media" in body)),
        header(f"{slug}.html", nav=nav),
        body.rstrip(),
        footer(with_nav=nav),
        f'<script src="{asset("js/site.js")}" defer></script>\n'
        + (f'<script src="{asset("js/lp-steps.js")}" defer></script>\n'
           if slug.startswith("lp-") else "")
        + '</body>\n</html>',
    ]
    return strip_comments("\n".join(parts) + "\n")


def main():
    check = "--check" in sys.argv
    import registry
    written, drift = 0, []
    pages = [s for s in registry.PAGES if is_live(s)]
    staged = [s["slug"] for s in registry.PAGES if not is_live(s)]
    posts = [s for s in pages if s.get("date") and s.get("card")]
    cards = post_cards(posts)
    titles = {s["slug"]: s["title"] for s in pages}
    for spec in pages:
        out = ROOT / f"{spec['slug']}.html"
        html = build_page(spec["slug"], spec["title"], spec["desc"],
                          spec.get("robots", "index,follow"),
                          spec.get("nav", True),
                          spec.get("service"),
                          titles=titles,
                          post=spec if spec.get("date") else None,
                          cards=cards)
        if check:
            if not out.exists() or out.read_text() != html:
                drift.append(spec["slug"])
        else:
            out.write_text(html)
            written += 1
    if check:
        print(f"drift: {drift}" if drift else "all pages match content sources")
        sys.exit(1 if drift else 0)
    print(f"built {written} pages (as of {TODAY})")
    if staged:
        print(f"staged, not live yet: {', '.join(staged)}")

    # ---- sitemap.xml -------------------------------------------------------
    # Only pages the registry actually lets Google index. The paid LPs, the
    # thank-you page and the legal pages are noindex on purpose — listing them
    # here would contradict their own meta tag and waste crawl budget.
    # lastmod (added 2026-10-07) = content_lastmod(), the content source's last
    # commit date. A post staged ahead of its date never claims a lastmod
    # earlier than the day it went live.
    urls = []
    for spec in pages:
        if "noindex" in spec.get("robots", "index,follow"):
            continue
        slug = spec["slug"]
        loc = f"{CANONICAL}/" if slug == "index" else f"{CANONICAL}/{slug}.html"
        lm = content_lastmod(slug)
        if spec.get("date") and (not lm or lm < spec["date"]):
            lm = spec["date"]
        if slug == "blog" and posts:            # a new card changes the index
            lm = max(lm or "", max(p["date"] for p in posts))
        lm_tag = f"<lastmod>{lm}</lastmod>" if lm else ""
        urls.append(f"  <url><loc>{loc}</loc>{lm_tag}"
                    f"<priority>{'1.0' if slug == 'index' else '0.8'}</priority></url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n")
    print(f"wrote sitemap.xml ({len(urls)} indexable urls)")

    # ---- legacy URL redirects ---------------------------------------------
    # ⛔ DO NOT DELETE. Google still shows sitelinks for the OLD WordPress site
    # (Contact Us / OUR WORK / About Us / DESIGN / Our services / Outdoor
    # Living), and those point at directory URLs like /about/. This site serves
    # .html files, so every one of them 404s [v 2026-08-13 - all 9 probed, all 404].
    # Anyone clicking Creative Edge in Google would hit a dead page.
    #
    # GitHub Pages has no server-side redirects, so each legacy path gets a stub
    # index.html: instant meta-refresh for humans, rel=canonical so Google
    # consolidates the old URL onto the new one, noindex so the stub itself
    # never ranks. Extra aliases that may never have existed are harmless.
    REDIRECTS = {
        "about": "about.html",
        "about-us": "about.html",
        "contact": "contact.html",
        "contact-us": "contact.html",
        "our-work": "our-work.html",
        "work": "our-work.html",
        "gallery": "our-work.html",
        "portfolio": "our-work.html",
        "design": "design.html",
        "landscape-design": "design.html",
        "services": "services.html",
        "our-services": "services.html",
        "outdoor-living": "outdoor-living.html",
        "outdoor-living-spaces": "outdoor-living.html",
        "pools": "pools.html",
        "pools-spas": "pools.html",
        "retaining-walls": "retaining-walls.html",
        "commercial": "commercial.html",
        "blog": "blog.html",
        "news": "blog.html",
        "home": "",
    }
    made = 0
    for old, new in REDIRECTS.items():
        target = f"{CANONICAL}/{new}" if new else f"{CANONICAL}/"
        d = ROOT / old
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta http-equiv="refresh" content="0; url={target}">\n'
            f'<link rel="canonical" href="{target}">\n'
            '<meta name="robots" content="noindex,follow">\n'
            '<title>Redirecting…</title>\n'
            f'<script>window.location.replace("{target}");</script>\n'
            '</head>\n<body>\n'
            f'<p>This page has moved. <a href="{target}">Continue to Creative Edge Outdoor Living</a>.</p>\n'
            '</body>\n</html>\n')
        made += 1
    print(f"wrote {made} legacy-URL redirect stubs")

    # ---- 404 --------------------------------------------------------------
    # GitHub Pages serves /404.html for anything unmatched. Without it a bad
    # link shows GitHub's own branded 404, which looks like the site is broken.
    (ROOT / "404.html").write_text(build_page(
        "404-body", "Page not found | Creative Edge Outdoor Living",
        "That page has moved. Find outdoor living, pools, retaining walls and "
        "contact details for Creative Edge in Vernon and the North Okanagan.",
        robots="noindex,follow") if (CONTENT / "404-body.html").exists() else
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex,follow">\n'
        '<title>Page not found | Creative Edge Outdoor Living</title>\n'
        # ROOT-RELATIVE on purpose (Codex R1 S4, 2026-11-28; matches the 404
        # hand-branded in 31f1999): GitHub Pages serves this file at ANY missing
        # path, so a relative href would resolve to /missing/css/site.css.
        '<link rel="icon" type="image/png" href="/img/favicon-64.png">\n'
        f'<link rel="stylesheet" href="/{asset("css/site.css")}">\n'
        '</head>\n<body id="top">\n'
        '<header>\n'
        f'  <a href="/"><img class="logo" src="/{asset("img/ce-lockup-white.svg")}" width="747" height="155" alt="Creative Edge Outdoor Living"></a>\n'
        '</header>\n'
        '<section class="band"><div class="wrap" style="max-width:720px;text-align:center;padding:80px 0">\n'
        '<p class="kicker">Creative Edge Outdoor Living</p>\n'
        '<h1>That page has <span class="em">moved</span></h1>\n'
        '<p class="lede">We rebuilt the site, so some older links no longer work. '
        'Everything is still here, just in a new spot.</p>\n'
        f'<p style="margin-top:28px"><a class="btn" href="{CANONICAL}/">Go to the homepage</a></p>\n'
        '<p style="margin-top:18px">Or jump straight to '
        f'<a href="{CANONICAL}/outdoor-living.html">outdoor living</a>, '
        f'<a href="{CANONICAL}/pools.html">pools</a>, '
        f'<a href="{CANONICAL}/retaining-walls.html">retaining walls</a> or '
        f'<a href="{CANONICAL}/contact.html">contact us</a>.</p>\n'
        f'<p style="margin-top:24px">Prefer to talk? <a href="tel:{PHONE_HREF}">{PHONE_TEXT}</a></p>\n'
        '</div></section>\n</body>\n</html>\n')
    print("wrote 404.html")

    # ---- robots.txt --------------------------------------------------------
    # Replaces the staging Disallow. On the custom domain this file IS read
    # (host root), unlike on the github.io project URL where it was a no-op.
    (ROOT / "robots.txt").write_text(
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {CANONICAL}/sitemap.xml\n")
    print("wrote robots.txt (allow + sitemap)")

    # ---- cross-client leak guard ------------------------------------------
    # ⛔ DO NOT REMOVE. Three real leaks shipped to live client sites before this
    # existed, all written as helpful engineering comments by someone who forgot
    # the file is public:
    #   2026-08-30  this site served KDT's name + a territory carve-up
    #   2026-08-31  js/site.js served "KDT's $452/week of zero"
    #   2026-08-31  thank-you.html named Dustin
    # The checker is SHARED (apex_tooling/leak_guard.py) and reads the client
    # roster from the spine, so it covers clients signed after this was written.
    # It is deliberately non-fatal here: this build is run mid-measurement-window
    # and a hard exit could leave a half-written site. It shouts instead.
    try:
        import subprocess, os
        guard = os.path.expanduser("~/apex_tooling/leak_guard.py")
        if not os.path.exists(guard):
            # The Monday GitHub Action has no leak guard. Saying "clean" there
            # would be a lie; posts are guarded when they are staged, on the Mac.
            print("leak guard NOT run (not on this machine); staged posts were guarded at staging")
            return
        r = subprocess.run(
            [sys.executable, guard, str(ROOT), "--client", "creative_edge"],
            capture_output=True, text=True, timeout=120)
        out = r.stdout.strip()
        if r.returncode == 1:
            print("\n" + "=" * 70)
            print("⛔ CROSS-CLIENT LEAK IN THIS BUILD — DO NOT DEPLOY")
            print(out[:2000])
            print("=" * 70)
        elif "REVIEW" in out:
            # exit 0, but a human still has to look: bare first names live here,
            # and the real 2026-08-31 "Dustin" leak was exactly this shape.
            print("\n" + "-" * 70)
            print("⚠️  LEAK GUARD: review-tier hits — LOOK BEFORE DEPLOYING")
            print(out[:1500])
            print("-" * 70)
        else:
            print(out.splitlines()[-1] if out else "leak guard: clean")
    except Exception as e:                      # never let the guard break a build
        print(f"⚠️  leak guard did not run ({e}) — check by hand before deploying")


if __name__ == "__main__":
    main()
