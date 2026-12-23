#!/usr/bin/env python3
"""
Build The Mimeograph static site (framing version).

    python3 build.py   -> writes index.html, imprints.html, catalog.html, dispatches.html,
                          reading.html, rules.html, shop.html, family.html, about.html

Imprints live in the IMPRINTS list below. Add one, rebuild, commit, push.
"""
import html, json, pathlib

SHOP_URL = ""   # fill in when the shop exists
HERE = pathlib.Path(__file__).parent

NAV = [("index.html", "Home"), ("imprints.html", "Imprints"), ("catalog.html", "Catalog"),
       ("dispatches.html", "Dispatches"), ("reading.html", "Reading"), ("rules.html", "Rules"),
       ("shop.html", "Shop"), ("family.html", "Family"), ("about.html", "About")]

IMPRINTS = [
    dict(name="Aramchek Press", status="First imprint",
         blurb="The press arm of Aramchek Records. Liner notes, broadsides, lyric sheets, and the occasional pamphlet from the people who make the records."),
    dict(name="Radio Free Sloth Dispatches", status="Planned",
         blurb="Essays and transmissions from the Scientifiction Institute, the slow way, by sloth."),
    dict(name="The Back Room Chapbooks", status="Planned",
         blurb="Short fiction and poems on a few folded pages. Stapled. Passed hand to hand."),
    dict(name="Your Imprint Here", status="Open call",
         blurb="Have a voice the front office would not print? Say so. The house is built to hold many presses."),
]

def esc(s): return html.escape(s, quote=True)

def page(fn, title, desc, body, hero=""):
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == fn else ""}>{l}</a></li>' for h, l in NAV)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="icon" href="img/mark.svg" type="image/svg+xml">
<link rel="preload" href="fonts/anton-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/style.css?v=12">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="index.html"><img src="img/mark.svg" alt=""><span>The Mimeograph</span></a>
<button class="menu-btn" id="menu-btn" aria-expanded="false" aria-controls="site-nav" hidden><span class="bars" aria-hidden="true"></span><span>Menu</span></button>
<nav id="site-nav" aria-label="Main"><ul>{items}</ul></nav>
</div></header>
{hero}<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<b>The Mimeograph</b> &middot; a house for subverted voices &middot; many imprints, one stencil.<br>
Run on a hand-cranked budget. Print this site, copy it, pass it on.
</div></footer>
<script>
(function(){{var d=document,h=d.documentElement,btn=d.getElementById('menu-btn'),nav=d.getElementById('site-nav');if(!btn||!nav)return;
h.classList.add('js');btn.hidden=false;
function set(o){{btn.setAttribute('aria-expanded',o);h.classList.toggle('menu-open',o)}}
btn.addEventListener('click',function(){{set(btn.getAttribute('aria-expanded')!=='true')}});
d.addEventListener('keydown',function(e){{if(e.key==='Escape'&&btn.getAttribute('aria-expanded')==='true'){{set(false);btn.focus()}}}});
d.addEventListener('click',function(e){{if(!nav.contains(e.target)&&!btn.contains(e.target))set(false)}});
}})();
</script>
<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "81097d7811c141ba84101179e8999129"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""

RULES = [
 "<b>Print what the front office would not.</b> If everyone already agrees, it does not need us.",
 "<b>Truth first, polish second.</b> A smudged true page beats a clean false one.",
 "<b>Many voices, one house.</b> No single voice owns the stencil. Imprints are welcome to disagree with each other.",
 "<b>Keep it cheap.</b> If it cannot be copied for the price of paper and ink, we are doing it wrong.",
 "<b>Make copies and give them away.</b> Every issue ships as a page you can print, fold, and hand to a stranger.",
 "<b>Credit the hands.</b> Every piece carries the name of whoever made it, or the honest word “anonymous.”",
 "<b>Let the light through.</b> The iron prison has gaps. Print the gap.",
 "<b>Be funny where you can.</b> Tyrants hate being laughed at more than being argued with.",
 "<b>Check what is checkable.</b> Myth lives in plainly mythic places. Facts get sources.",
 "<b>Break any rule on this sheet before you break faith with the truth.</b>",
]

def rules_list(n=None, cls=""):
    rs = RULES[:n] if n else RULES
    return f'<ol class="rules {cls}">' + "".join(f"<li><span>{r}</span></li>" for r in rs) + "</ol>"

def imprint_cards():
    return "".join(
        f'<div class="card"><span class="soon">{esc(i["status"])}</span><h3>{esc(i["name"])}</h3><p>{esc(i["blurb"])}</p></div>'
        for i in IMPRINTS)


# ---- Dispatches: one Markdown file per post in dispatches/ (header block between --- lines) ----
import re, datetime
try:
    import markdown as _md
except ImportError:
    _md = None

def load_posts():
    posts = []
    for p in sorted((HERE / "dispatches").glob("*.md")):
        raw = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
        if not m: raise SystemExit(f"{p.name}: missing header block")
        meta = {}
        for line in m.group(1).split("\n"):
            if ": " in line:
                k, v = line.split(": ", 1)          # split at the FIRST ": " (titles may hold colons)
                meta[k.strip().lower()] = v.strip()
        for need in ("title", "byline", "date", "slug"):
            if not meta.get(need): raise SystemExit(f"{p.name}: header is missing {need}")
        body = re.sub(r"<[^>]+>", "", m.group(2)).strip()   # no raw HTML in stories
        meta["body"] = body
        posts.append(meta)
    return sorted(posts, key=lambda d: (d["date"], d["slug"]), reverse=True)

def md_to_html(text):
    if _md: return _md.markdown(text, extensions=["extra", "sane_lists"])
    return "".join(f"<p>{esc(par)}</p>" for par in re.split(r"\n\s*\n", text) if par.strip())

def pretty_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"

def dsp(h):
    return h

def feed_xml(posts):
    """RSS for dispatches. A post header line like `quilt: workers` tags it for Atomic Quilt's feed."""
    from email.utils import format_datetime
    base = "https://themimeograph.com/"
    items = ""
    for po in posts:
        when = datetime.datetime.fromisoformat(po["date"]).replace(hour=12, tzinfo=datetime.timezone.utc)
        desc = po.get("summary") or re.sub(r"\s+", " ", po["body"])[:240]
        cat = f'<category>quilt:{esc(po["quilt"])}</category>' if po.get("quilt") else ""
        items += (f'<item><title>{esc(po["title"])}</title><link>{base}dispatches/{esc(po["slug"])}.html</link>'
                  f'<guid>{base}dispatches/{esc(po["slug"])}.html</guid><pubDate>{format_datetime(when)}</pubDate>'
                  f'<description>{esc(desc)}</description>{cat}</item>')
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>The Mimeograph: Dispatches</title>'
            f'<link>{base}dispatches.html</link><description>News and notes from the house.</description>{items}</channel></rss>')

def post_page(po):
    body = (f'<p class="kicker-d"><a class="backlink" href="dispatches.html">&larr; All Dispatches</a></p>'
            f'<h1 class="page">{esc(po["title"])}</h1>'
            f'<p class="byline">By {esc(po["byline"])} &middot; {esc(pretty_date(po["date"]))}'
            + (f' &middot; {esc(po["imprint"])}' if po.get("imprint") else "") + '</p>'
            f'<article class="story">{md_to_html(po["body"])}</article>')
    h = page("dispatches.html", f'{po["title"]} | The Mimeograph', po.get("summary") or f'A dispatch from The Mimeograph by {po["byline"]}.', body)
    h = h.replace('<head>', '<head>\n<base href="../">', 1)
    return h.replace('href="#main"', f'href="dispatches/{po["slug"]}.html#main"', 1)

def excerpt_html(body, limit=420):
    """First ~limit characters of the story as paragraphs; returns (html, was_cut)."""
    paras = [re.sub(r"\s+", " ", re.sub(r"[#>*_`]", "", p)).strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    out, used, cut = [], 0, False
    for k, p in enumerate(paras):
        room = limit - used
        if room <= 0: cut = True; break
        if len(p) > room:
            p = p[:room].rsplit(" ", 1)[0].rstrip(" ,;:-") + "\u2026"; cut = True
            out.append(p); break
        out.append(p); used += len(p)
        if k < len(paras) - 1 and used >= limit: cut = True; break
    else:
        pass
    if len(out) < len(paras): cut = True
    return "".join(f"<p>{esc(p)}</p>" for p in out), cut

def dispatch_cards(posts):
    if not posts:
        return '<div class="card"><span class="soon">Coming soon</span><h3>First dispatch</h3><p>Nothing here yet. The ink is still wet on the opening sheet.</p></div>'
    cards = []
    for po in posts:
        url = f'dispatches/{esc(po["slug"])}.html'
        ex, cut = excerpt_html(po["body"])
        cards.append(
            f'<div class="card dispatch"><h3><a href="{url}">{esc(po["title"])}</a></h3>'
            f'<p class="byline">{esc(po["byline"])} &middot; {esc(pretty_date(po["date"]))}</p>'
            f'<div class="excerpt{" cut" if cut else ""}">{ex}</div>'
            f'<p class="more"><a href="{url}">Continue reading &rarr;</a></p></div>')
    return "".join(cards)

def build():
    out = {}

    hero = """<section class="hero"><img class="art" src="img/hero.svg" alt="">
<div class="wrap"><p class="kicker">A house for subverted voices</p>
<h1>The<br>Mimeograph</h1>
<p class="lede">The light is trying to get through the black iron prison. We cut a stencil in the gap and run off a few hundred copies.</p>
<a class="btn" href="rules.html">Read the rules</a><a class="btn alt" href="imprints.html">See the imprints</a></div></section>
"""
    out["index.html"] = page("index.html", "The Mimeograph | a house for subverted voices",
        "The Mimeograph is a publishing house for subverted voices: many imprints, one stencil.", f"""
<p class="kicker-d">The Mimeo Revolution, again</p>
<h2 style="border-top:0;margin-top:.2rem">It is time for that again.</h2>
<p class="lead">In the 1960s and 70s, poets and cranks and artists with a stencil and a hand crank put out hundreds of small magazines that the big houses would never touch. The machine was cheap, the ink was messy, and the work was alive. We think the moment has come around again.</p>
<p class="lead">The Mimeograph is not one voice. It is an umbrella: a house with many presses under it, each free to sound like itself.</p>
<blockquote class="humphrey">“We are truth-seekers, and truth-speakers.”<cite>Saint Humphrey, patron sloth of the house</cite></blockquote>
<h2>Imprints</h2>
<div class="grid">{imprint_cards()}</div>
<h2>The rules, abridged</h2>
{rules_list(3, "teaser")}
<p><a href="rules.html">Read all ten rules</a></p>
""", hero)

    out["imprints.html"] = page("imprints.html", "Imprints | The Mimeograph", "The presses that live under The Mimeograph.", f"""
<p class="kicker-d">Many presses, one stencil</p><h1 class="page">Imprints</h1>
<p class="lead">Each imprint keeps its own voice and its own look. The house provides the machine, the paper, and the nerve.</p>
<div class="grid">{imprint_cards()}</div>
<div class="frame"><div class="medal red">An open call</div>
<p>If you run a zine, a label, a newsletter, or a one-person press and want a roof, write to us. Imprints are listed in a single data file, so a new one can go up in minutes.</p></div>
""")

    out["catalog.html"] = page("catalog.html", "Catalog | The Mimeograph", "Issues and broadsides from the house.", f"""
<p class="kicker-d">Issues, broadsides, pamphlets</p><h1 class="page">Catalog</h1>
<p class="lead">Every issue will ship as a web page and as a print-ready sheet you can run off yourself.</p>
<div class="grid">
<div class="card"><span class="soon">Coming soon</span><h3>Issue No. 1</h3><p>The first dispatch from the house. Stencil is being cut.</p></div>
<div class="card"><span class="soon">Coming soon</span><h3>Aramchek Press, Broadside 1</h3><p>A single sheet from the first imprint.</p></div>
</div>
""")

    posts = load_posts()
    out["dispatches.html"] = dsp(page("dispatches.html", "Dispatches | The Mimeograph", "News and notes from the house.", f"""
<p class="kicker-d">Notes from the press room</p><h1 class="page">Dispatches</h1>
<p class="lead">Short news items, announcements, and transmissions. The house is also its own newsroom.</p>
<div class="grid">{dispatch_cards(posts)}</div>
"""))
    for po in posts:
        out[f'dispatches/{po["slug"]}.html'] = post_page(po)
    out["dispatches/feed.xml"] = feed_xml(posts)

    out["reading.html"] = page("reading.html", "Reading | The Mimeograph", "Reviews and recommended reading.", f"""
<p class="kicker-d">Pass it on</p><h1 class="page">Reading</h1>
<p class="lead">Reviews, recommendations, and a shelf of things we think you should read next.</p>
<h2>On the shelf</h2>
<ul class="shelf">
<li><b>The Mimeo Revolution</b><br><span class="muted">Small-press histories from the 1960s and 70s. Start with the magazines themselves where you can find them.</span></li>
<li><b>Valis, by Philip K. Dick</b><br><span class="muted">Pink light, a buried empire, and a very good reason to keep a press running.</span></li>
<li><b>Radio Free Albemuth, by Philip K. Dick</b><br><span class="muted">Where the name Aramchek comes from.</span></li>
</ul>
""")

    out["rules.html"] = page("rules.html", "The Mimeograph Rules", "Ten rules for a house of subverted voices.", f"""
<p class="kicker-d">Post it where people will see it</p><h1 class="page">The Mimeograph Rules</h1>
<p class="lead">Ten rules. Print this page, tape it to something.</p>
{rules_list()}
<blockquote class="humphrey">“We are truth-seekers, and truth-speakers.”<cite>Saint Humphrey</cite></blockquote>
""")

    shop_body = (f'<p class="lead">The shop is open.</p><p><a class="btn" href="{esc(SHOP_URL)}" rel="noopener">Go to the shop</a></p>'
                 if SHOP_URL else
                 '<p class="lead">Broadsides, zines, and house merch will live here.</p><div class="card"><span class="soon">Coming soon</span><h3>The shop</h3><p>Nothing on the shelves yet.</p></div>')
    out["shop.html"] = page("shop.html", "Shop | The Mimeograph", "House merch and printed matter.",
        f'<p class="kicker-d">Take some home</p><h1 class="page">Shop</h1>{shop_body}')

    fam = json.load(open(HERE / "family.json"))
    cards = "".join(
        f'<div class="card fam"><a class="fam-pic" href="{esc(f["url"])}" rel="noopener"><img src="{esc(f["image"])}" alt="{esc(f["name"])}" loading="lazy"></a><h3>{esc(f["name"])}</h3><p>{esc(f["blurb"])}</p><p><a href="{esc(f["url"])}" rel="noopener">Visit {esc(f["name"])}</a></p></div>'
        for f in fam)
    out["family.html"] = page("family.html", "Family | The Mimeograph", "The Scientifiction Institute family of sites.",
        f'<p class="kicker-d">The rest of the print shop</p><h1 class="page">Family</h1><p class="lead">The rest of the Scientifiction Institute family. The Mimeograph is one of its presses.</p><div class="grid">{cards}</div>')

    out["about.html"] = page("about.html", "About | The Mimeograph", "About the house.", f"""
<p class="kicker-d">Who runs the machine</p><h1 class="page">About</h1>
<p class="lead">The Mimeograph is a house for subverted voices, run by a small crew that likes paper, noise, and the truth, in no fixed order.</p>
<p>It began as a home for Aramchek Press and grew into an umbrella. The name is a nod to the cheap duplicator that let a generation of writers and artists bypass the gatekeepers.</p>
<p>The ink was black, but the copies we remember were purple. (The purple came from the spirit duplicator, the mimeograph's cousin, and the memory has blurred them together. We left the blur in on purpose.)</p>
<p>Contact: coming soon.</p>
""")
    return out

if __name__ == "__main__":
    for fn, content in build().items():
        (HERE / fn).parent.mkdir(exist_ok=True)
        (HERE / fn).write_text(content, encoding="utf-8")
        print("wrote", fn)
