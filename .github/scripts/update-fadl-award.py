"""One-time update: make the Fadl Shaker award the hero + first story.

Reads index.html, applies the replacements below (each must match exactly
once, otherwise the script fails without writing anything), then writes
index.html back.
"""

import pathlib
import re

p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, "expected exactly 1 occurrence, found %d: %s" % (n, old[:100])
    s = s.replace(old, new)


def rep_re(pattern, new):
    global s
    found = re.findall(pattern, s, flags=re.DOTALL)
    assert len(found) == 1, "expected exactly 1 regex match, found %d: %s" % (
        len(found),
        pattern[:100],
    )
    s = re.sub(pattern, lambda m: new, s, count=1, flags=re.DOTALL)


# 1. Ticker: first item becomes the Fadl award.
# Locate the ticker's Rana item from its plain-ASCII anchor text inside
# the ticker (<span class="move"> ... hero), then replace the whole
# <span>...</span> item -- its exact bytes vary (lookalike characters).
move_i = s.find('<span class="move">')
assert move_i > 0, "ticker <span class=\"move\"> not found"
hero_i = s.find('<div class="hero"', move_i)
assert hero_i > 0, "hero not found"
anchors = [m.start() for m in re.finditer("Rana Samaha", s[move_i:hero_i])]
assert len(anchors) == 1, "expected exactly 1 Rana mention in the ticker, found %d" % len(anchors)
j = move_i + anchors[0]
print("TICKER CONTEXT:", repr(s[j - 120 : j + 200]))
item_open = s.rfind("<span", 0, j)
assert item_open > 0, "ticker item opening <span> not found"
item_close = s.find("</span></span>", j)
assert item_close > 0, "ticker item closing </span></span> not found"
item_end = item_close + len("</span></span>")
print("TICKER ITEM:", repr(s[item_open:item_end]))
s = (
    s[:item_open]
    + """<span><b>AWARD</b> — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award at the first Official MENA Millions Awards in Dubai<span class="dot">●</span></span>"""
    + s[item_end:]
)

# 2. Hero background image.
rep(
    """<img class="bg" src="cairo-frequency-rana-post.jpg" alt="Rana Samaha portrait" />""",
    """<img class="bg" src="cairo-frequency-fadl-award-post.jpg" alt="Fadl Shaker portrait" />""",
)

# 3. Hero "when" label.
rep(
    """<p class="when" id="drop-when">OUT NOW — Wednesday, Dec 9</p>""",
    """<p class="when" id="drop-when">AWARD — Wednesday, Dec 9</p>""",
)

# 4. Hero headline.
rep_re(
    r"""<h2>Rana Samaha.*?Takhatitik.*?</h2>""",
    """<h2>Fadl Shaker — Outstanding Lifetime Achievement Award</h2>""",
)

# 5. Hero paragraph.
rep_re(
    r"""<p><b>Rana Samaha</b> is back with a brand-new single.*?</p>""",
    """<p><b>Fadl Shaker</b> has been honoured with the <b>Outstanding Lifetime Achievement Award</b> at the first <b>Official MENA Millions Awards (IFPI)</b> in Dubai. The award was received on his behalf by <b>Echo Sounds</b> and <b>Warner Music MENA</b> — and reports say Qatar's film committee has reached a preliminary agreement to turn his life story into a feature film.</p>""",
)

# 6. New Fadl feature article first; demote the Rana article to a plain story.
# The file has two <article class="story feature"> tags; the Rana one is the
# one whose figure uses the Rana post image.
tag = '<article class="story feature">'
positions = []
start = 0
while True:
    i = s.find(tag, start)
    if i < 0:
        break
    positions.append(i)
    start = i + len(tag)
rana = [i for i in positions if "cairo-frequency-rana-post.jpg" in s[i : i + 600]]
assert len(rana) == 1, "expected exactly 1 Rana feature article, found %d" % len(rana)
i = rana[0]
indent = s[:i].split("\n")[-1]
lines = [
    '<article class="story feature">',
    indent + '      <figure>',
    indent + '        <img src="cairo-frequency-fadl-award-post.jpg" alt="Fadl Shaker portrait" />',
    indent + '      </figure>',
    indent + '      <div class="body">',
    indent + '        <div class="meta"><span class="chip">Award</span><span class="chip dark">Fadl Shaker</span><time datetime="2026-12-09">Dec 9, 2026</time></div>',
    indent + '        <h3>AWARD — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award at the first Official MENA Millions Awards in Dubai</h3>',
    indent + '        <p><b>Fadl Shaker</b> has been honoured with the <b>Outstanding Lifetime Achievement Award</b> at the first <b>Official MENA Millions Awards (IFPI)</b> in Dubai. The award was received on his behalf by <b>Echo Sounds</b> and <b>Warner Music MENA</b>. Reports also say Qatar\'s film committee has reached a preliminary agreement to turn his life story into a feature film.</p>',
    indent + '        <dl class="facts">',
    indent + '          <div><dt>Artist</dt><dd>Fadl Shaker</dd></div>',
    indent + '          <div><dt>Award</dt><dd>Outstanding Lifetime Achievement Award</dd></div>',
    indent + '          <div><dt>Event</dt><dd>First Official MENA Millions Awards (IFPI), Dubai</dd></div>',
    indent + '          <div><dt>Received by</dt><dd>Echo Sounds and Warner Music MENA, on his behalf</dd></div>',
    indent + '          <div><dt>Also reported</dt><dd>Qatar feature film about his life story (preliminary agreement)</dd></div>',
    indent + '        </dl>',
    indent + '        <a class="more" href="https://www.instagram.com/p/DgvQEbqTs2e/" target="_blank" rel="noopener">See the post on Instagram ↗</a>',
    indent + '      </div>',
    indent + '</article>',
]
fadl_block = "\n".join(lines)
s = s[:i] + fadl_block + "\n" + indent + '<article class="story">' + s[i + len(tag):]

# 7. Latest-post link points to the Fadl post.
rep(
    """<a class="btn ghost" href="https://www.instagram.com/p/DgvJgYsJU5D/" target="_blank" rel="noopener">Our latest post</a>""",
    """<a class="btn ghost" href="https://www.instagram.com/p/DgvQEbqTs2e/" target="_blank" rel="noopener">Our latest post</a>""",
)

assert "DgvQEbqTs2e" in s
assert "Fadl Shaker — Outstanding Lifetime Achievement Award" in s
assert s.count('<article class="story feature">') == 2
p.write_text(s, encoding="utf-8")
print("Fadl award update applied OK")
