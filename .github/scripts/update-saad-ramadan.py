"""One-time update: make the Saad Ramadan single the hero + first story.

Reads index.html, applies the replacements below (each must match exactly
once, otherwise the script fails without writing anything), then writes
index.html back. Base is the live main-branch index.html, which already
features the Fadl Shaker award as hero + first story.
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


# 0. Sanity: base must be the live Fadl-era file.
assert "DgvQEbqTs2e" in s, "base file is not the Fadl-era index.html"
assert "Fadl Shaker — Outstanding Lifetime Achievement Award" in s

# 1. Ticker: prepend the Saad item as the first item, keeping the Fadl
# award item (and all others) after it. Ticker items are bare
# <b>LABEL</b> -- text<span class="dot">●</span> lines, no outer <span>.
rep(
    """<b>AWARD</b> — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award at the first Official MENA Millions Awards in Dubai<span class="dot">●</span>""",
    """<b>OUT NOW</b> — Saad Ramadan drops new single «Ehna Elrayein»<span class="dot">●</span>\n          <b>AWARD</b> — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award at the first Official MENA Millions Awards in Dubai<span class="dot">●</span>""",
)

# 2. Hero background image.
rep(
    """<img class="bg" src="cairo-frequency-fadl-award-post.jpg" alt="Fadl Shaker portrait" />""",
    """<img class="bg" src="cairo-frequency-saad-post.jpg" alt="Saad Ramadan portrait" />""",
)

# 3. Hero "when" label.
rep(
    """<p class="when" id="drop-when">AWARD — Wednesday, Dec 9</p>""",
    """<p class="when" id="drop-when">OUT NOW — Wednesday, Dec 9</p>""",
)

# 4. Hero headline.
rep(
    """<h2>Fadl Shaker — Outstanding Lifetime Achievement Award</h2>""",
    """<h2>Saad Ramadan — “Ehna Elrayein” Out Now</h2>""",
)

# 5. Hero paragraph (exact hero text; the story paragraph differs:
# ". Reports also say" instead of "— and reports say").
rep(
    """<p><b>Fadl Shaker</b> has been honoured with the <b>Outstanding Lifetime Achievement Award</b> at the first <b>Official MENA Millions Awards (IFPI)</b> in Dubai. The award was received on his behalf by <b>Echo Sounds</b> and <b>Warner Music MENA</b> — and reports say Qatar's film committee has reached a preliminary agreement to turn his life story into a feature film.</p>""",
    """<p>Lebanese star <b>Saad Ramadan</b> is back with a brand-new single — <b>“Ehna Elrayein”</b> — a tango-flavoured love song in Egyptian dialect that turns the noise of the world into a dance of joy and defiance. Written &amp; composed by <b>Nour El Din Mohamed</b>, arranged by <b>Omar Sabbagh</b>, produced by <b>Mawla Production</b>, with the official music video out now on his YouTube channel. Out now on YouTube and all streaming platforms.</p>""",
)

# 6. New Saad feature article first; demote the Fadl article to a plain story.
# The file has two <article class="story feature"> tags; the Fadl one is the
# one whose figure uses the Fadl award post image.
tag = '<article class="story feature">'
positions = []
start = 0
while True:
    i = s.find(tag, start)
    if i < 0:
        break
    positions.append(i)
    start = i + len(tag)
fadl = [i for i in positions if "cairo-frequency-fadl-award-post.jpg" in s[i : i + 600]]
assert len(fadl) == 1, "expected exactly 1 Fadl feature article, found %d" % len(fadl)
i = fadl[0]
indent = s[:i].split("\n")[-1]
lines = [
    '<article class="story feature">',
    indent + '      <figure>',
    indent + '        <img src="cairo-frequency-saad-post.jpg" alt="Saad Ramadan portrait" />',
    indent + '      </figure>',
    indent + '      <div class="body">',
    indent + '        <div class="meta"><span class="chip">Out Now</span><span class="chip dark">Saad Ramadan</span><time datetime="2026-12-09">Dec 9, 2026</time></div>',
    indent + '        <h3>OUT NOW — Saad Ramadan drops new single «Ehna Elrayein»</h3>',
    indent + '        <p>Lebanese singer <b>Saad Ramadan</b> has released <b>“Ehna Elrayein”</b> — a tango-flavoured love song in Egyptian dialect about choosing joy and defiance in the face of the world\'s noise. Written &amp; composed by Nour El Din Mohamed, arranged by Omar Sabbagh, produced by Mawla Production, with the official music video out now on his YouTube channel. The song is out now on YouTube and all streaming platforms.</p>',
    indent + '        <dl class="facts">',
    indent + '          <div><dt>Artist</dt><dd>Saad Ramadan (@saad_ramadan)</dd></div>',
    indent + '          <div><dt>Song</dt><dd>“Ehna Elrayein” — new single, out now</dd></div>',
    indent + '          <div><dt>Lyrics &amp; Music</dt><dd>Nour El Din Mohamed</dd></div>',
    indent + '          <div><dt>Arrangement</dt><dd>Omar Sabbagh</dd></div>',
    indent + '          <div><dt>Production</dt><dd>Mawla Production</dd></div>',
    indent + '          <div><dt>Video</dt><dd>Official music video out now on YouTube</dd></div>',
    indent + '        </dl>',
    indent + '        <a class="more" href="https://www.instagram.com/p/Dgva6LRGuV0/" target="_blank" rel="noopener">See the post on Instagram →</a>',
    indent + '      </div>',
    indent + '</article>',
]
saad_block = "\n".join(lines)
s = s[:i] + saad_block + "\n" + indent + '<article class="story">' + s[i + len(tag):]

# 7. Latest-post link points to the Saad post.
rep(
    """<a class="btn ghost" href="https://www.instagram.com/p/DgvQEbqTs2e/" target="_blank" rel="noopener">Our latest post</a>""",
    """<a class="btn ghost" href="https://www.instagram.com/p/Dgva6LRGuV0/" target="_blank" rel="noopener">Our latest post</a>""",
)

# Final checks: Saad is hero + first story, Fadl is still present as a
# regular story, and nothing else was dropped. (The hero headline string
# "Fadl Shaker — Outstanding Lifetime Achievement Award" is intentionally
# gone: step 4 replaced it. The Fadl story survives as its h3 + paragraph,
# whose text is wrapped in <b> tags, e.g. <b>Fadl Shaker</b> has been honoured.)
assert "Dgva6LRGuV0" in s
assert s.count("https://www.instagram.com/p/Dgva6LRGuV0/") == 2, "Saad post link should appear twice (story + footer)"
assert s.count("https://www.instagram.com/p/DgvQEbqTs2e/") == 1, "Fadl post link should appear once (story only)"
assert s.count("cairo-frequency-saad-post.jpg") == 2, "Saad image should appear twice (hero + story)"
assert s.count("cairo-frequency-fadl-award-post.jpg") == 1, "Fadl image should appear once (story only)"
assert "Saad Ramadan — “Ehna Elrayein” Out Now" in s
assert "OUT NOW — Saad Ramadan drops new single «Ehna Elrayein»" in s
assert "<b>OUT NOW</b> — Saad Ramadan drops new single «Ehna Elrayein»" in s
assert "<b>AWARD</b> — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award" in s
assert "AWARD — Fadl Shaker honoured with the Outstanding Lifetime Achievement Award" in s
assert "<b>Fadl Shaker</b> has been honoured" in s
assert "Takhatitik" in s and "Rana Samaha" in s
assert s.count('<article class="story feature">') == 2
p.write_text(s, encoding="utf-8")
print("Saad Ramadan update applied OK")
