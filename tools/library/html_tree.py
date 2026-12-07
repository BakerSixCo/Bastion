"""Publisher HTML pages into section rows, checked by a second, independent parser (task html-tree-1).

Source cards (docs/source-cards-design.md) are built from section rows in tools/library/pack.py's format. Lay sources
are mostly publisher HTML pages, so they get their own path into the same rows. Standard method: follow the
publisher's own structure (h1-h6, lists, tables, callouts the page marks as a warning), never a model's.

    tools/.venv-docling/Scripts/python -I tools/library/html_tree.py \
        --register tools/knowledge/source-pilot/register.json --out tools/library/out/html
    tools/.venv-docling/Scripts/python -I tools/library/html_tree.py --page saved.html --url https://www.cdc.gov/...

The first extraction needs lxml (installed in tools/.venv-docling, not in the system Python).

Main content only: each site has a recorded content selector (SITES) and drop selectors; navigation, footers,
asides, "related pages" blocks, share buttons, scripts, forms and text the page hides are left out. A host with no
recorded selector fails closed. Images are never carded: each one with alt text is skipped with a note; so is every
embedded iframe, video, audio, object, embed and canvas, and every inline SVG that holds text.

Every visible text of the page is accounted for: it is in a row, or in a "left out" note (report.json "leftOut") with
the rule that left it out, including all text outside the content selector ("outside content") and headings no row
shows ("heading without rows"). The page fails closed when left-out text holds a safety word or qualifier
(SAFETY_WORDS), alone or read together with the left-out text next to it ("joined left-out text"), and when a drop cuts
visible text out of a block whose other text is kept ("cut from inside kept text"), unless the note only repeats
headings the rows show, each linked to that heading's id, or it is on the reviewed allowance list
(html-allowances.json), which names the site, the page path, the rule and the text's SHA-256.

Rows (pack.py's fields): kind prose / list / table / warning; path = the heading path; text as the page shows it
(white space collapsed as a browser does, <br> kept as a line break); cells for tables (rectangular, spanned cells
repeated in every slot they cover, short rows padded with ""); items for lists ([depth, marker, text] lines, the
marker being "1." / "a." / "i." for ordered lists as numbered by the page, "•" for bullets, "" for continuation lines
and definition lists); pages [1], printed [null], boxes [], ocr false; format "html", url and the file's sha256.

Parse check: the same bytes are extracted three times, and any difference fails the page (no rows are written for it):
  1. lxml.html: libxml2's C tokenizer, entity decoder and tree builder, walked recursively with lxml's text/tail model;
  2. CPython's html.parser: a pure-Python tokenizer and html.unescape, our own open-element stack with HTML's implied
     end tags, consumed in one pass over the start/end/data events (no tree, no tail), after a pre-scan for the ids
     that disclosure controls open;
  3. html5lib: the WHATWG HTML parsing algorithm (its own decoder, tokenizer and tree construction), whose tree is
     read by the first extraction's walk.
They share only configuration and output formatting (site selectors, the tag tables, list-marker style, how rows are
assembled from blocks). Decoding, tokenizing, tree building, white-space handling and table grids are written twice.
Rows, reading order, every list item, every table cell and every note must be equal. Text is never fixed by hand.
"""
from __future__ import annotations

import argparse
import codecs
from dataclasses import dataclass, field
import difflib
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import platform
import re
import sys
import tempfile
from urllib.parse import urlsplit
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pack  # noqa: E402  row validation, digests and JSON bytes are pack.py's own

# ---------------------------------------------------------------------------------------------------------------
# Shared configuration: what counts as main content, what is left out, and how blocks become rows.

WS = " \t\n\r\f"                                   # HTML's ASCII white space (not NBSP)
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
LISTS = {"ul", "ol", "menu", "dl"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track",
        "wbr", "keygen"}
# Never content: not rendered as text, or interactive chrome.
SKIP_TAGS = {"head", "title", "script", "style", "noscript", "template", "svg", "math", "iframe", "object", "embed",
             "video", "audio", "canvas", "map", "area", "form", "input", "select", "option", "optgroup", "textarea",
             "datalist", "dialog", "meta", "link", "base", "param", "source", "track"}
# Page chrome by HTML's own semantics: navigation, footers and side content.
CHROME_TAGS = {"nav", "footer", "aside"}
# Classes that hide text from the page (screen-reader-only or display:none utility classes).
HIDDEN_CLASSES = {"sr-only", "usa-sr-only", "visually-hidden", "visuallyhidden", "element-invisible", "hide-offscreen",
                  "u-visually-hidden", "screen-reader-text", "show-for-sr", "hidden", "hide", "d-none", "invisible"}
DISPLAY_KEYWORDS = {
    "none", "contents", "block", "inline", "run-in", "flow", "flow-root", "table", "flex", "grid", "ruby", "list-item",
    "inline-block", "inline-table", "inline-flex", "inline-grid", "table-row-group", "table-header-group",
    "table-footer-group", "table-row", "table-cell", "table-column-group", "table-column", "table-caption", "ruby-base",
    "ruby-text", "ruby-base-container", "ruby-text-container", "-webkit-box", "-webkit-inline-box", "-ms-flexbox",
    "-ms-inline-flexbox"}
VISIBILITY_KEYWORDS = {"visible", "hidden", "collapse"}
CSS_WIDE = {"inherit", "initial", "unset", "revert", "revert-layer"}
SHOWN_AT_SIZE = re.compile(r"d-(?:sm|md|lg|xl|xxl)-(?!none$)[a-z-]+$")
# Block-level tags: they end the current line of text.
BLOCKS = HEADINGS | LISTS | {
    "address", "article", "aside", "blockquote", "body", "caption", "center", "dd", "details", "dialog", "dir",
    "div", "dt", "fieldset", "figcaption", "figure", "footer", "form", "header", "hgroup", "hr", "html", "legend",
    "li", "main", "nav", "p", "pre", "section", "summary", "table", "tbody", "td", "tfoot", "th", "thead", "tr"}
# A callout is a warning when its classes say warning, caution, danger, emergency or error (USWDS
# usa-alert--warning / --error / --emergency, Bootstrap alert-danger). An info, success or notice variant
# (usa-alert--info, alert-success) is ordinary prose. A bare "alert" class or role="alert" with no modifier stays a
# warning: when the page does not say which kind, the callout is treated as the more serious one.
WARNING_WORDS = {"warning", "caution", "danger", "emergency", "error"}
CALM_WORDS = {"info", "success", "notice"}
WARNING_TAGS = {"div", "section", "article", "p", "blockquote", "aside"}
BULLET = "•"
CLASS_SPLIT = re.compile(r"[ \t\n\r\f]+")
# Embedded media are never carded but always noted ("embedded video skipped"), so a section whose substance is a
# video cannot pass as complete. An inline SVG is noted, and its text listed as left out, only when it holds text (a
# drawn chart or sign); an icon with none is left out silently.
MEDIA = {"iframe", "video", "audio", "object", "embed", "canvas", "svg"}
# Left out without being listed: these never hold text a reader sees (code, styles, metadata, an SVG's tooltip title,
# a form field's value). Media inside them are not noted either: they are never shown (WHATWG parsers read a
# textarea's markup as text; libxml2 and html.parser as elements, which the three extractions then all leave out).
TEXTLESS = {"head", "title", "script", "style", "template", "math", "meta", "link", "base", "param", "source", "track",
            "textarea"}
# Outside the content regions, what never shows text. Not <head>: libxml2 leaves body content in it when a page has
# no <body> tag, and its own children (title, script, style) are textless anyway.
HIDES_OUTSIDE = TEXTLESS - {"head"}
# Elements that end one "outside content" note and start the next: page landmarks and sectioning elements.
OUTSIDE_BREAKS = {"header", "nav", "footer", "aside", "main", "section", "article", "form", "dialog"}
# The parse check cannot see a shared-configuration mistake (a drop or hidden rule removing real content), so all
# left-out text is listed, and the page fails closed when it holds one of these, unless that exact text is on the
# reviewed allowance list. Case-insensitive, whole words, ' also matches ’. Besides warnings, the list holds the
# qualifiers whose loss changes who or when an instruction is for (review round 2: "For adults only." left out of a
# card leaves an instruction that reads as meant for everyone).
SAFETY_WORDS = ("warning", "warnings", "caution", "cautions", "danger", "dangers", "dangerous", "do not", "don't",
                "never", "not", "emergency", "emergencies", "poison", "poisons", "poisoned", "poisoning", "poisonous",
                "seek medical", "only", "except", "unless", "adult", "adults", "child", "children", "kid", "kids",
                "infant", "infants", "baby", "babies", "toddler", "toddlers", "elderly", "breastfeeding", "years old",
                "age", "ages", "aged")
# The emergency number however it is written: 911, 9-1-1, 9 1 1, 9.1.1, with dashes of any kind, "call" before it.
EMERGENCY_NUMBER = r"(?:call\s+)?9[\s.\-‐‑‒–—]*1[\s.\-‐‑‒–—]*1"
# Labels of in-page navigation: left-out text made only of these and of headings the rows keep loses nothing.
NAV_LABELS = frozenset({"on this page", "on this page navigation", "in this section", "contents", "table of contents",
                        "page contents", "jump to"})
SAFETY = re.compile(r"\b(?:" + "|".join([re.escape(word).replace("'", "['’]").replace(r"\ ", r"\s+")
                                         for word in SAFETY_WORDS] + [r"pregnan\w*", EMERGENCY_NUMBER]) + r")\b", re.I)


class Refused(Exception):
    """The page cannot be turned into rows faithfully (fails closed)."""


@dataclass(frozen=True)
class Selector:
    """One compound CSS selector: tag, #id, .class and [attr] / [attr=value], no combinators."""
    text: str
    tag: str | None = None
    id: str | None = None
    classes: tuple = ()
    attrs: tuple = ()

    def matches(self, tag, attrs):
        if self.tag and tag != self.tag:
            return False
        if self.id is not None and attrs.get("id") != self.id:
            return False
        if self.classes and not set(self.classes) <= set(class_names(attrs)):
            return False
        return all(name in attrs and (value is None or attrs.get(name) == value) for name, value in self.attrs)


SELECTOR_PART = re.compile(r"#(?P<id>[A-Za-z0-9_-]+)|\.(?P<cls>[A-Za-z0-9_-]+)"
                           r"|\[(?P<attr>[a-z][a-z0-9_:-]*)(?:=(?P<q>[\"']?)(?P<val>[^\"'\]]*)(?P=q))?\]")


def selector(text):
    tag = re.match(r"[a-z][a-z0-9]*", text)
    position = tag.end() if tag else 0
    ids, classes, attrs = [], [], []
    while position < len(text):
        part = SELECTOR_PART.match(text, position)
        if not part:
            raise ValueError(f"unsupported selector {text!r}")
        if part["id"]:
            ids.append(part["id"])
        elif part["cls"]:
            classes.append(part["cls"])
        else:
            attrs.append((part["attr"], part["val"] if part["val"] is not None else None))
        position = part.end()
    if len(ids) > 1 or not (tag or ids or classes or attrs):
        raise ValueError(f"unsupported selector {text!r}")
    return Selector(text, tag[0] if tag else None, ids[0] if ids else None, tuple(classes), tuple(attrs))


@dataclass(frozen=True)
class Site:
    name: str
    main: tuple
    drop: tuple = ()
    drop_sections: tuple = ()          # headings whose whole section is a related-pages block
    refuse_paths: str | None = None    # URL paths that must never be carded (copyrighted parts of a site)
    checked: str = ""                  # the page the rule was checked against
    allow: frozenset = frozenset()     # reviewed left-out texts: (page path, rule, SHA-256 of the text)
    reveal: tuple = ()                 # collapsed panels the reader opens with a tap (kept although hidden)
    layout: tuple = ()                 # tables the publisher's CMS marks as page layout: read as plain blocks

    def describe(self, path=None):
        allowances = sorted(a for a in self.allow if path is None or a[0] == path)
        return {"site": self.name, "main": [s.text for s in self.main], "drop": [s.text for s in self.drop],
                "dropSections": list(self.drop_sections), "reveal": [s.text for s in self.reveal],
                "layoutTables": [s.text for s in self.layout], "refusePaths": self.refuse_paths,
                "allowances": [list(a) for a in allowances], "checkedOn": self.checked}


def site(name, main, drop=(), drop_sections=(), refuse_paths=None, checked="", allow=(), reveal=(), layout=()):
    """One site's rules. An allowance is (page path, rule, SHA-256): it lets that exact left-out text, left out by
    that rule on that page of this site, hold a safety word or be cut from kept text (review round 2: a digest alone
    let a PDF link's reviewed title also excuse a warning another rule dropped on another page)."""
    allow = frozenset(tuple(a) for a in allow)
    for allowance in allow:
        if (len(allowance) != 3 or not str(allowance[0]).startswith("/") or not allowance[1]
                or not re.fullmatch(r"[0-9a-f]{64}", str(allowance[2]))):
            raise ValueError(f"{name}: an allowance is (page path, rule, SHA-256 of the left-out text): {allowance!r}")
    return Site(name, tuple(map(selector, main)), tuple(map(selector, drop)), tuple(drop_sections),
                refuse_paths, checked, allow, tuple(map(selector, reveal)), tuple(map(selector, layout)))


ALLOWANCES = Path(__file__).resolve().parent / "html-allowances.json"


def reviewed(host):
    """The reviewed allowances recorded for one site (html-allowances.json), as (page path, rule, SHA-256)."""
    entries = json.loads(ALLOWANCES.read_text(encoding="utf-8"))["allowances"]
    return [(page, entry["rule"], entry["sha256"]) for entry in entries if entry["site"] == host
            for page in entry["pages"]]


# Content selectors per site, each checked on a real page: fetched here 2026-12-07 (plain GET, default user agent)
# or, where marked "snapshot", on lay-sources-1's saved HTTP body of the same date.
# Main: every selector must match; matches are read in document order. Drop: left out with everything inside.
SITES = {
    "cdc.gov": site(
        "CDC", [".syndicate"],                 # CDC marks its own syndicated content with class "syndicate"
        drop=[".noindex", ".page-mobile-bar", ".related-pages", "[data-journey-next]", ".dfe-section__nav",
              # player and card controls: "Show Text Description", "View Larger", "Low Resolution Video", "Download"
              # and a linked resource's date
              ".see-text", ".links-options", ".file_links_container", ".download-container",
              "time.dfe-curated-link__date"],
        reveal=[".dfe-image-description"],     # an infographic's text version, behind a "View text description" tap
        checked="https://www.cdc.gov/heat-health/about/index.html",
        allow=reviewed("cdc.gov")),
    "wwwnc.cdc.gov": site(
        "CDC Travelers' Health", ["div#mainclass"],   # the cdc.gov rule does not fit: no "syndicate" class here
        drop_sections=["More Information"],
        checked="https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes (snapshot 2026-12-07)",
        allow=reviewed("wwwnc.cdc.gov")),
    "nps.gov": site(
        "NPS", ["div#main"],
        drop=[".modal", ".vjs-embed-control", ".result-details", ".Article__Kicker", ".TagList", ".SharedContentTags",
              "#ParkFooter", ".figcredit", ".RelatedGrid", ".ListingGrid"],   # dialogs, video controls, tags, cards
        layout=["table.CS_Layout_Table"],      # park pages: CommonSpot marks its page-layout tables this way
        checked="https://www.nps.gov/articles/safe-river-crossings.htm and 8 more (snapshots 2026-12-07)",
        allow=reviewed("nps.gov")),
    "fs.usda.gov": site(
        "USDA Forest Service", ["div.usa-layout-docs__main"],
        checked="https://www.fs.usda.gov/visit/know-before-you-go/if-you-get-lost (snapshot 2026-12-07)",
        allow=reviewed("fs.usda.gov")),
    "noaa.gov": site(
        "NOAA", ["h1.c-page-title", "div.c-field--name-field-body"],   # the side column repeats other pages
        checked="https://www.noaa.gov/jetstream/ocean/rip-currents/rip-current-safety (snapshot 2026-12-07)",
        allow=reviewed("noaa.gov")),
    "ready.gov": site(
        "Ready.gov (FEMA)", ["#block-uswds-ready-page-title", "#block-uswds-ready-ready2017-system-main"],
        drop=[".fema-link"],                   # FEMA link buttons: in-page jump links, links to PDFs and pages
        drop_sections=["Additional Resources"],
        checked="https://www.ready.gov/heat",
        allow=reviewed("ready.gov")),
    "weather.gov": site(
        "NWS", ["h1.location-pagetitle", "div.cms-content"],
        drop=[".one-third-last"],              # side column: resource links and poster image map
        reveal=["div.toggle"],                 # collapsed sections opened by tapping their title
        checked="https://www.weather.gov/safety/heat-illness",
        allow=reviewed("weather.gov")),
    "medlineplus.gov": site(
        "MedlinePlus health topics", ["div.page-title", "section#topsum_section"],
        refuse_paths=r"^/(?:spanish/)?(?:ency|druginfo|herb)/",   # A.D.A.M. encyclopedia and licensed drug/herb text
        checked="https://medlineplus.gov/heatillness.html",
        allow=reviewed("medlineplus.gov")),
    "epa.gov": site(
        "EPA", ["article.article"], drop=[".box--related-info"],
        checked="https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water",
        allow=reviewed("epa.gov")),
    "fda.gov": site(
        "FDA", ["h1.content-title", "div[role=main]"], drop=["a.btn"],      # Print & Share / language buttons
        drop_sections=["Related Resources"],
        checked="https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods",
        allow=reviewed("fda.gov")),
}


def site_for(url):
    parts = urlsplit(url or "")
    host = (parts.hostname or "").lower()
    host = host[4:] if host.startswith("www.") else host
    rule = SITES.get(host)
    if parts.scheme != "https" or rule is None:
        raise Refused(f"no content selector recorded for {host or url!r}")
    if rule.refuse_paths and re.match(rule.refuse_paths, parts.path):
        raise Refused(f"{parts.path} is outside the pages BASTION may card on {host}")
    return rule


def class_names(attrs):
    return [name for name in CLASS_SPLIT.split(attrs.get("class") or "") if name]


def left_out(tag, attrs, rule, targets=frozenset()):
    """The rule that leaves this element out (with everything inside it), or None when it is kept. targets: the ids
    the page's disclosure controls open (disclosure_targets)."""
    if tag in SKIP_TAGS:
        return f"skipped <{tag}>"
    if tag in CHROME_TAGS:
        return f"chrome <{tag}>"
    return (page_hides(tag, attrs, rule, targets)
            or next((f"drop selector {s.text}" for s in rule.drop if s.matches(tag, attrs)), None))


def page_hides(tag, attrs, rule, targets):
    """Why the page hides this element from the reader, or None. A collapsed accordion or tab panel is content the
    reader opens with a tap (USWDS marks it "hidden"), but only when a control on the page opens it: a button or link
    whose aria-controls or href="#id" names it (review round 2: an "accordion" class alone published copy the
    publisher never shows). A site's own reviewed reveal rule (Site.reveal) stands as recorded."""
    names = class_names(attrs)
    panel = (any("accordion" in name.lower() for name in names)
             or (attrs.get("role") or "").strip(WS).lower() == "tabpanel")
    if (panel and attrs.get("id") in targets) or any(s.matches(tag, attrs) for s in rule.reveal):
        return None
    hidden = HIDDEN_CLASSES.intersection(names)
    if hidden == {"d-none"} and any(SHOWN_AT_SIZE.match(name) for name in names):
        hidden = set()                   # Bootstrap "d-none d-md-block": shown on wider screens
    if "hidden" in attrs:
        return "hidden attribute"
    if hidden:
        return f"hidden class {min(hidden)}"
    if style_hidden(attrs.get("style")):
        return "hidden style"
    return None


def style_hidden(style):
    """True when an inline style hides the element (display:none, visibility:hidden or collapse). As in CSS, the
    declaration that wins is the last one, an !important one over any normal one, and one a browser would reject (an
    unknown value) is skipped. A style with a CSS escape is read as hidden: its text is then listed and checked."""
    style = style or ""
    if "\\" in style:
        return bool(re.search(r"display|visibility", style, re.I))
    winners = {}
    for declaration in re.sub(r"/\*.*?(?:\*/|$)", "", style, flags=re.S).split(";"):
        name, colon, value = declaration.partition(":")
        name, value = name.strip(WS).lower(), value.strip(WS).lower()
        if not colon or name not in ("display", "visibility"):
            continue
        important = re.search(r"![ \t\n\r\f]*important$", value)
        if important:
            value = value[:important.start()].strip(WS)
        words = value.split()
        known = DISPLAY_KEYWORDS if name == "display" else VISIBILITY_KEYWORDS
        if not words or not (set(words) <= known or (len(words) == 1 and words[0] in CSS_WIDE)) or (
                len(words) > 1 and {"none", "contents"} & set(words)):
            continue
        if important or not winners.get(name, (False, ""))[0]:
            winners[name] = (bool(important), value)
    return (winners.get("display", (False, ""))[1] == "none"
            or winners.get("visibility", (False, ""))[1] in ("hidden", "collapse"))


def disclosure_targets(controls):
    """The ids that disclosure controls open, from (tag, attributes) of every element: each id an aria-controls
    names, and the #id of a link or button's href."""
    found = set()
    for tag, attrs in controls:
        found.update(CLASS_SPLIT.split(attrs.get("aria-controls") or ""))
        href = (attrs.get("href") or "").strip(WS)
        if tag in ("a", "button") and href.startswith("#") and len(href) > 1:
            found.add(href[1:])
    found.discard("")
    return frozenset(found)


def is_warning(tag, attrs):
    if tag not in WARNING_TAGS:
        return False
    words = set()
    for name in class_names(attrs):
        if "__" not in name:             # a BEM element (usa-alert__body) is a part of a callout, not a callout
            words.update(word for word in re.split(r"[-_]+", name.lower()) if word)
    if words & WARNING_WORDS:
        return True
    alert = "alert" in words or (attrs.get("role") or "").strip().lower() == "alert"
    return alert and not words & CALM_WORDS


def html_int(value, default):
    """HTML's rules for parsing integers: leading white space, optional sign, leading digits; else the default."""
    match = re.match(r"[ \t\n\r\f]*([-+]?\d+)", value or "")
    return int(match[1]) if match else default


def roman(n):
    out = []
    for value, letters in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
                           (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= value:
            out.append(letters)
            n -= value
    return "".join(out)


def ol_marker(n, style):
    if style in ("a", "A") and n >= 1:
        letters = ""
        while n:
            n, rest = divmod(n - 1, 26)
            letters = chr(97 + rest) + letters
        return (letters.upper() if style == "A" else letters) + "."
    if style in ("i", "I") and 1 <= n < 4000:
        return (roman(n).upper() if style == "I" else roman(n)) + "."
    return f"{n}."


def render_line(line):
    depth, marker, text = line
    lead = "  " * depth
    if marker and text:
        return f"{lead}{marker} {text}"
    return lead + (marker or text)


def render_lines(lines):
    return "\n".join(render_line(line) for line in lines)


def plain(text):
    """Left-out text as it is listed, hashed and searched: every run of white space (NBSP too) as one space."""
    return " ".join(text.split())


def safety_word(match):
    return " ".join(match.group(0).lower().replace("’", "'").split())


def left_note(rule, text, path, **extra):
    """One left-out region: the rule that dropped it, its first 120 characters, the SHA-256 of its whole text (what
    an allowance names) and the safety words in it."""
    text = plain(text)
    found = sorted({safety_word(m) for m in SAFETY.finditer(text)})
    return {"note": "left out", "rule": rule, **extra, "text": text[:120],
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "safety": found, "path": path}


def rule_label(note):
    """The rule part of an allowance's key: the rule, and for a dropped section its heading."""
    return f"{note['rule']}: {note['heading']}" if "heading" in note else note["rule"]


def joined_note(pieces, path):
    """Contiguous left-out texts read together: a note for the safety words that only appear across their joins
    ("Do" and "not" left out one after the other read "do not"), or None."""
    texts = [text for text in map(plain, pieces) if text]
    if len(texts) < 2:
        return None
    bounds, at = [], 0
    for text in texts:
        bounds.append((at, at + len(text)))
        at += len(text) + 1
    joined = " ".join(texts)
    across = sorted({safety_word(m) for m in SAFETY.finditer(joined)
                     if not any(start <= m.start() and m.end() <= end for start, end in bounds)})
    return dict(left_note("joined left-out text", joined, path), safety=across) if across else None


def table_text(caption, grid):
    return "\n".join(([caption] if caption else []) + [" | ".join(cells) for cells in grid])


def block_text(block):
    kind = block[0]
    if kind == "heading":
        return block[2]
    if kind == "prose":
        return block[1]
    if kind in ("warning", "list"):
        return render_lines(block[1])
    if kind == "table":
        return table_text(block[1], block[2])
    if kind == "dropped":
        return block[2]
    return ""                            # notes: an image's alt text is not page text


def assemble(blocks, rule):
    """Blocks from any extraction into rows and notes: heading paths, related-section drops, in-page link lists, and
    a "left out" note for every visible text no row shows. Left-out notes with no row or shown heading between them
    are contiguous: read together, they get a "joined left-out text" note for safety words across their joins."""
    items = []                           # in page order: ("row", row) / ("heading", entry) / ("note", note, text)
    path = []                            # heading entries: level, text, ids, shown (in an emitted row's path)
    section = None                       # a related section being left out by its heading
    checks = []                          # (note, links, rest): left-out text that may only repeat shown headings
    targets = {}                         # heading id -> the heading path it opens
    opened = set()                       # heading paths opened so far

    def close_section():
        nonlocal section
        if section is not None:
            text = " ".join(section["parts"])
            items.append(("note", left_note("drop section", text, section["path"], heading=section["heading"]), text))
            section = None

    for block in blocks:
        kind = block[0]
        here = [entry["text"] for entry in path]
        if section is not None:
            if kind == "end":
                if block[1] == section["token"]:       # the heading's container closed: so does its section
                    close_section()
                continue
            if kind != "heading" or block[1] > section["level"]:
                if kind == "note" and block[1]["note"].startswith("embedded "):
                    items.append(("note", dict(block[1], path=here), None))   # media in a left-out section
                else:
                    section["parts"].append(block_text(block))
                continue
            close_section()
        if kind == "end":
            continue
        if kind == "heading":
            level, text, ids, token = block[1:]
            if not text:
                items.append(("note", {"note": "empty heading", "level": level, "path": here}, None))
                continue
            while path and path[-1]["level"] >= level:
                path.pop()
            if text in rule.drop_sections:
                section = {"level": level, "heading": text, "parts": [text], "path": [e["text"] for e in path],
                           "token": token}
                continue
            entry = {"level": level, "text": text, "ids": ids, "shown": False, "path": [e["text"] for e in path]}
            path.append(entry)
            items.append(("heading", entry))
            full = entry["path"] + [text]
            for value in ids:
                targets.setdefault(value, full)
            if tuple(full) in opened:        # two publisher sections with one heading path: their rows would merge
                items.append(("note", {"note": "repeated heading path", "path": full}, None))
            opened.add(tuple(full))
            continue
        if kind == "note":
            items.append(("note", dict(block[1], path=here), None))
            continue
        if kind == "dropped":
            rule_name, text, info = block[1:]
            outside = rule_name == "outside content"
            note = left_note(rule_name, text, [] if outside else here, **({"inline": True} if info["inline"] else {}))
            items.append(("note", note, text))
            checks.append((note, info["links"], info["rest"]))
            continue
        if kind == "prose":
            row = {"kind": "prose", "text": block[1]}
        elif kind == "warning":
            row = {"kind": "warning", "text": render_lines(block[1])}
        elif kind == "list":
            lines, jump, links = block[1:]
            # An empty line inside an item shows nothing: dropped, and blank lines in an item's text closed up.
            lines = [[depth, marker, BLANK_LINES.sub("\n", text)] for depth, marker, text in lines if marker or text]
            if not lines:
                continue
            if jump:
                while items and items[-1][0] == "note" and items[-1][1].get("inList"):
                    items.pop()              # the links of a left-out in-page link list are not kept text
                text = render_lines(lines)
                note = left_note("in-page link list", text, here, items=len(lines))
                items.append(("note", note, text))
                checks.append((note, links, ""))
                continue
            row = {"kind": "list", "text": render_lines(lines), "items": [list(line) for line in lines]}
        elif kind == "table":
            caption, grid = block[1], block[2]
            if not any(cell for cells in grid for cell in cells):
                items.append(("note", {"note": "empty table left out", "path": here}, None))
                continue
            row = {"kind": "table", "text": table_text(caption, grid), "cells": grid}
            if caption:
                row["caption"] = caption
        else:
            raise AssertionError(kind)
        if not any(ch.isalnum() for ch in row["text"]):
            items.append(("note", {"note": "no words, left out", "kind": row["kind"], "text": row["text"],
                                   "path": here}, None))
            continue
        row["path"] = here
        for entry in path:
            entry["shown"] = True
        items.append(("row", row))
    close_section()

    shown = {(plain(e["text"]).casefold(), i) for kind, e, *_ in items if kind == "heading" and e["shown"]
             for i in e["ids"]}
    for note, links, rest in checks:     # e.g. an "On this page" list whose every link goes to a shown heading
        if links and all(href.startswith("#") and (plain(text).casefold(), href[1:]) in shown for text, href in links) \
                and nav_only(rest):
            note["repeats"] = "kept headings"
    rows, notes, run = [], [], []        # run: the contiguous left-out notes so far, with their whole texts

    def end_run():
        joined = joined_note([text for _, text in run], run[0][0]["path"]) if run else None
        if joined:
            notes.append(joined)
        run.clear()

    for kind, thing, *rest in items:
        if kind == "row" or (kind == "heading" and thing["shown"]):
            end_run()
            if kind == "row":
                rows.append(thing)
            continue
        if kind == "heading":            # a heading no row shows is text the reader sees and the card leaves out
            note = left_note("heading without rows", thing["text"], thing["path"])
            notes.append(note)
            run.append((note, thing["text"]))
            continue
        notes.append(thing)
        if rest[0] is not None:
            run.append((thing, rest[0]))
    end_run()
    labels = footnote_labels(rows)
    for note in notes:
        note.pop("inList", None)
        if note["note"] == "link" and "target" in note:
            note["targetPath"] = targets.get(note["target"])
        elif note["note"] == "footnote mark" and note["target"] is None and not mark_labelled(note["mark"], labels):
            note["note"] = "superscript"     # an exponent (m²): no footnote on the page has this label
    return rows, notes


BLANK_LINES = re.compile(r"\n[ \t]*(?:\n[ \t]*)+")


def footnote_labels(rows):
    """Where a footnote's label can stand on the page: the start of every line of every row, every list item's text,
    and every ordered-list marker (strict: a numbered step also counts)."""
    starts = []
    for row in rows:
        starts += (row.get("text") or "").split("\n")
        for _, marker, text in row.get("items") or []:
            starts += [text, marker]
    return [" ".join(start.split()) for start in starts if start.strip()]


def mark_labelled(mark, labels):
    """True when every number or symbol of a <sup> mark starts some label on the page: "12", "12.", "12)", "[12]" or
    "¹²" before the text, or the symbol itself."""
    parts = [part for part in re.split(r"[\[\],\u2013-]", mark) if part] or [mark]
    for part in parts:
        if part[0].isdigit():
            pattern = re.compile(r"\[?(?:" + part + "|" + part.translate(SUPERSCRIPT) + r")(?:[.)\]]|\s|\Z)")
        else:
            pattern = re.compile(re.escape(part))
        if not any(pattern.match(label) for label in labels):
            return False
    return True


def nav_only(text):
    """True when the text is empty or made only of "On this page"-style labels."""
    rest = " " + plain(text).casefold() + " "
    for label in sorted(NAV_LABELS, key=len, reverse=True):
        while f" {label} " in rest:
            rest = rest.replace(f" {label} ", " ")
    return not rest.strip()


def collapsed(value):
    return " ".join(part for part in CLASS_SPLIT.split(value or "") if part)


def image_note(attrs):
    """Every <img> in the content is noted. Only an empty alt (WCAG H67) marks it decorative ("decorative"): role
    presentation or none and aria-hidden only hide an image from assistive technology, and it stays visible on the
    page, so with alt text it is content (review round 3)."""
    alt = attrs.get("alt")
    note = {"note": "image skipped", "alt": None if alt is None else collapsed(alt)}
    if alt is not None and not note["alt"]:
        note["decorative"] = 'alt=""'
    return note


# A footnote mark: a <sup>, or an in-page link (href="#..."), whose whole text (white space removed) is a mark: numbers
# ("12", "3,4", "5-7", "[2]") or, in a <sup>, footnote symbols. Its digits are shown as superscript digits, so the mark
# stays apart from the word ("symptoms:¹²", never "symptoms:12"), and it is noted with the id the link names.
FOOTNOTE_NUMBERS = re.compile(r"\[?[0-9]{1,3}(?:[,–-][0-9]{1,3})*\]?\Z")
FOOTNOTE_SYMBOLS = re.compile(r"[*†‡§¶]{1,3}\Z")
SUPERSCRIPT = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def mark_kind(tag, attrs):
    """"sup" or "anchor" for an element that may hold a footnote mark, else None."""
    if tag == "sup":
        return "sup"
    if tag == "a" and (attrs.get("href") or "").strip(WS).startswith("#"):
        return "anchor"
    return None


NOTED = object()    # put in the open collectors when a mark inside them is noted: a mark is noted once


def footnote_mark(kind, attrs, pieces):
    """(note, superscript) for the text an element showed (its pieces), or (None, False) when it is not a mark."""
    if any(piece is NOTED for piece in pieces):
        return None, False
    mark =re.sub(r"[ \t\n\r\f]+", "", "".join(pieces))
    numbers = FOOTNOTE_NUMBERS.match(mark)
    if not (numbers or (kind == "sup" and FOOTNOTE_SYMBOLS.match(mark))):
        return None, False
    target = (attrs.get("href") or "").strip(WS)[1:] if kind == "anchor" else ""
    return {"note": "footnote mark", "mark": mark, "target": target or None}, bool(numbers) and "[" not in mark


def link_note(pieces, attrs, in_list):
    """A link in the content: its text as shown, so a section made only of link titles can be told apart, and for an
    in-page link (href="#id") the id it goes to ("target"; assemble adds the heading path that id opens). in_list:
    the link sits in a list that may turn out to be an in-page link list (left out, so its links are not noted)."""
    text = plain("".join(piece for piece in pieces if piece is not NOTED))
    if not text:
        return None
    note = {"note": "link", "text": text}
    href = (attrs.get("href") or "").strip(WS)
    if href.startswith("#"):
        note["target"] = href[1:]
    if in_list:
        note["inList"] = True
    return note


def inline_open(walk, tag, attrs, buffer):
    """Start collecting the text of a link (href) and of a possible footnote mark. buffer: the walk's current line."""
    opened = []
    if tag == "a" and attrs.get("href") is not None:
        opened.append(("link", [], walk.jump is not None))
    kind = mark_kind(tag, attrs)
    if kind:
        opened.append((kind, [], buffer, len(buffer)))
    walk.collect.extend(item[1] for item in opened)
    return opened


def inline_close(walk, opened, attrs, buffer):
    """At the element's end (innermost first): note the link or the footnote mark, and show a numeric mark's digits
    as superscript digits in the line, while that line is still the one the mark was written to."""
    for item in reversed(opened):
        walk.collect = [pieces for pieces in walk.collect if pieces is not item[1]]
        if item[0] == "link":
            note = link_note(item[1], attrs, item[2])
        else:
            note, superscript = footnote_mark(item[0], attrs, item[1])
            if superscript and buffer is item[2] and len(buffer) >= item[3]:
                buffer[item[3]:] = [piece.translate(SUPERSCRIPT) if isinstance(piece, str) else piece
                                    for piece in buffer[item[3]:]]
            if note:
                for pieces in walk.collect:
                    pieces.append(NOTED)
        if note:
            walk.note(note)


def media_note(tag, attrs, inner_source=""):
    """An embedded iframe, video, audio, object, embed or canvas: its title, aria-label and source host, if any.
    A video or audio without a src of its own names the host of its first <source src> (inner_source)."""
    note = {"note": f"embedded {tag} skipped"}
    for key, name in (("title", "title"), ("label", "aria-label")):
        if collapsed(attrs.get(name)):
            note[key] = collapsed(attrs.get(name))
    source = next((attrs[name] for name in ("src", "data", "data-src") if collapsed(attrs.get(name))), "")
    host = host_of(source or inner_source)
    if host:
        note["host"] = host
    return note


def host_of(url):
    try:
        return urlsplit((url or "").strip(WS)).hostname
    except ValueError:
        return None


# ---------------------------------------------------------------------------------------------------------------
# First extraction: lxml (libxml2), recursive walk over the element tree with lxml's text/tail model.

BREAK = object()


@dataclass
class Owner:
    """Who owns the next line inside a list, callout or cell: its depth and the marker it has not shown yet."""
    depth: int
    marker: str = ""


@dataclass
class ListState:
    kind: str
    depth: int
    counter: int = 1
    style: str = "1"


@dataclass
class Jump:
    ok: bool = True
    items: int = 0
    links: list = field(default_factory=list)       # each item's (link text, href)


@dataclass
class JumpItem:
    links: int = 0
    fragment: bool = False
    outside: bool = False
    href: str = ""
    text: list = field(default_factory=list)


@dataclass
class Gathered:
    """Left-out text as it is gathered: all of it, the part outside links, and each link's href and text."""
    parts: list = field(default_factory=list)
    rest: list = field(default_factory=list)
    links: list = field(default_factory=list)       # [href, [text]]
    link: list | None = None

    def add(self, text):
        self.parts.append(text)
        (self.rest if self.link is None else self.link[1]).append(text)

    def open_link(self, href):
        self.link = [href, []]
        self.links.append(self.link)

    def text(self):
        return plain("".join(self.parts))

    def info(self, inline=False):
        return {"inline": inline, "links": [(plain("".join(text)), href) for href, text in self.links],
                "rest": plain("".join(self.rest))}


def tree_text(pieces):
    joined = "".join("\n" if piece is BREAK else re.sub(r"[ \t\n\r\f]+", " ", piece) for piece in pieces)
    joined = re.sub(r" {2,}", " ", joined)
    return re.sub(r" ?\n ?", "\n", joined).strip(" \n")


class TreeWalk:
    def __init__(self, rule):
        self.rule = rule
        self.blocks = []
        self.run = []
        self.lines = None          # None at top level; else the lines of the current list, callout or cell
        self.sink = None           # what those lines are: "warning", "list", "cell" or "caption"
        self.owner = None
        self.items_open = 0
        self.lists = []
        self.heading = False
        self.raw = None            # text of an open <pre>
        self.jump = None
        self.jump_item = None
        self.link_depth = 0
        self.pending = []          # left-out regions after which this line has no kept text yet
        self.open = []             # per open element: [token], set once a heading in it opens a section
        self.tokens = 0
        self.targets = frozenset()
        self.regions, self.ancestors = set(), set()
        self.piece = Gathered()    # text outside the content regions
        self.collect = []          # open links and footnote marks: the text each has shown so far
        self.heading_notes = []    # notes made inside an open heading: they follow its heading block

    def note(self, note):
        (self.heading_notes if self.heading else self.blocks).append(("note", note))

    def page(self, root):
        hits = [0] * len(self.rule.main)
        matched, regions = set(), []
        for element in root.iter():
            if not isinstance(element.tag, str):
                continue
            hit = False
            for i, rule in enumerate(self.rule.main):
                if rule.matches(element.tag, element.attrib):
                    hits[i] += 1
                    hit = True
            if hit:
                if not any(parent in matched for parent in element.iterancestors()):
                    regions.append(element)
                matched.add(element)
        missing = [rule.text for rule, n in zip(self.rule.main, hits) if not n]
        if missing:
            raise Refused(f"content selector matched nothing: {', '.join(missing)}")
        self.targets = disclosure_targets((e.tag, e.attrib) for e in root.iter() if isinstance(e.tag, str))
        self.regions = set(regions)
        self.ancestors = {parent for region in regions for parent in region.iterancestors()}
        if root in self.regions:
            self.element(root)
            self.flush()
        else:
            self.outside_element(root, True)
        self.end_piece()
        return self.blocks

    # text outside the content regions: every visible text there is listed as left out
    def outside(self, node, visible):
        if visible and node.text:
            self.piece.add(node.text)
        for child in node:
            if isinstance(child.tag, str):
                if child in self.regions:
                    self.end_piece()
                    self.element(child)
                    self.flush()
                else:
                    self.outside_element(child, visible)
            if visible and child.tail:
                self.piece.add(child.tail)

    def outside_element(self, child, visible):
        tag = child.tag
        shows = visible and tag not in HIDES_OUTSIDE and not page_hides(tag, child.attrib, self.rule, self.targets)
        if tag in VOID:
            if shows and (tag in BLOCKS or tag == "br"):
                self.piece.add(" ")
                self.piece.add(" ")
            if child.text or len(child):         # what libxml2 nests in a void element follows it in HTML
                self.outside(child, visible)
            return
        if not shows and child not in self.ancestors:
            return
        cut = shows and tag in OUTSIDE_BREAKS
        gap = shows and not cut and tag in BLOCKS
        link = shows and tag == "a" and child.get("href") is not None
        if cut:
            self.end_piece()
        elif gap:
            self.piece.add(" ")
        if link:
            self.piece.open_link(child.get("href"))
        self.outside(child, shows)
        if link:
            self.piece.link = None
        if cut:
            self.end_piece()
        elif gap:
            self.piece.add(" ")

    def end_piece(self):
        text = self.piece.text()
        if text:
            self.blocks.append(("dropped", "outside content", text, self.piece.info()))
        self.piece = Gathered()

    # text and lines
    def has_text(self):
        if self.raw is not None:
            return any(piece.strip(WS) for piece in self.raw)
        return any(piece is not BREAK and piece.strip(WS) for piece in self.run)

    def text(self, value):
        for pieces in self.collect:
            pieces.append(value)
        if self.pending and value.strip(WS):
            for info in self.pending:            # kept text after a drop, in the same line: the drop is a cut
                info["inline"] = True
            self.pending = []
        if self.raw is not None:
            self.raw.append(value)
            return
        self.run.append(value)
        if self.jump_item is not None and self.link_depth:
            self.jump_item.text.append(value)
        if value.strip(WS):
            if self.jump_item is not None and not self.link_depth:
                self.jump_item.outside = True
            elif self.jump is not None and self.jump_item is None:
                self.jump.ok = False

    def flush(self):
        text = tree_text(self.run)
        self.run = []
        self.pending = []
        if text:
            self.emit(text)

    def emit(self, text):
        if self.lines is None:
            self.blocks.append(("prose", text))
        else:
            self.lines.append([self.owner.depth, self.owner.marker, text])
            self.owner.marker = ""

    def emit_pending(self):
        if self.lines is not None and self.owner.marker:
            self.lines.append([self.owner.depth, self.owner.marker, ""])
            self.owner.marker = ""

    def children(self, element):
        if element.text:
            self.text(element.text)
        for child in element:
            if isinstance(child.tag, str):
                self.element(child)
            if child.tail:
                self.text(child.tail)

    # elements
    def kept(self, element, empty=False):
        """False for an element that is left out, after noting what that leaves out."""
        rule = left_out(element.tag, element.attrib, self.rule, self.targets)
        if not rule:
            return True
        # The element itself, and media inside a left-out region (an SVG only when it holds text).
        for media in ([element] if empty else element.iter(*MEDIA)):
            if media.tag in MEDIA:
                if textless_between(media, element) or (
                        media.tag == "svg" and (empty or not dropped_text(media).text())):
                    continue
                inner = next((s.get("src") for s in media.iter("source") if collapsed(s.get("src"))), "") \
                    if media.tag in ("video", "audio") and not empty else ""
                self.blocks.append(("note", media_note(media.tag, media.attrib, inner)))
        if element.tag not in TEXTLESS:
            got = Gathered() if empty else dropped_text(element)
            if element.tag == "svg" and not got.text():
                return False
            info = got.info(inline=self.has_text())
            if not info["inline"]:
                self.pending.append(info)
            self.blocks.append(("dropped", rule, got.text(), info))
        return False

    def element(self, element, empty=False):
        tag, attrs = element.tag, element.attrib
        if tag in VOID and not empty and (element.text or len(element)):
            # libxml2 2.11 does not know HTML5's newer void elements (source, track, wbr, embed) and nests what
            # follows one inside it. In HTML that content follows the element, so it is read that way.
            self.element(element, empty=True)
            self.children(element)
            return
        if not self.kept(element, empty):
            return
        holder = [None]
        self.open.append(holder)
        opened = self.inline_open(tag, attrs)
        try:
            self.visit(element, tag, attrs)
        finally:
            self.open.pop()
        self.inline_close(opened, attrs)
        if holder[0] is not None:                # the end of a container that holds a section heading
            self.blocks.append(("end", holder[0]))

    def inline_open(self, tag, attrs):
        return inline_open(self, tag, attrs, self.raw if self.raw is not None else self.run)

    def inline_close(self, opened, attrs):
        inline_close(self, opened, attrs, self.raw if self.raw is not None else self.run)

    def visit(self, element, tag, attrs):
        if tag == "img":
            self.note(image_note(attrs))
            if self.jump_item is not None:
                self.jump.ok = False
            return
        if tag == "br":
            if self.raw is not None:
                self.raw.append("\n")
            else:
                self.run.append(" " if self.heading else BREAK)
            return
        if tag == "a" and self.jump_item is not None:
            self.jump_item.links += 1
            self.jump_item.href = attrs.get("href") or ""
            self.jump_item.fragment = self.jump_item.href.startswith("#")
            self.link_depth += 1
            try:
                self.dispatch(element, tag, attrs)
            finally:
                self.link_depth -= 1
            return
        self.dispatch(element, tag, attrs)

    def dispatch(self, element, tag, attrs):
        if tag in VOID:
            if tag == "hr" and not self.heading:
                self.flush()
            return
        if self.heading or self.raw is not None:
            gap = tag in BLOCKS and self.heading
            if gap:
                self.run.append(" ")
            self.children(element)
            if gap:
                self.run.append(" ")
            return
        if tag in HEADINGS and self.lines is None:
            self.flush()
            parent = self.open[-2] if len(self.open) > 1 else None
            if parent is not None and parent[0] is None:
                self.tokens += 1
                parent[0] = self.tokens
            ids = sorted({value for node in element.iter() if isinstance(node.tag, str)
                          for value in (node.get("id"), node.get("name") if node.tag == "a" else None) if value}
                         | anchor_before(element))
            self.heading = True
            self.children(element)
            self.heading = False
            text = tree_text(self.run)
            self.run, self.pending = [], []
            self.blocks.append(("heading", int(tag[1]), text, ids, parent[0] if parent else None))
            self.blocks.extend(self.heading_notes)
            self.heading_notes = []
            return
        if is_warning(tag, attrs):
            if self.lines is None:
                self.flush()
                self.container(element)
                return
            if self.sink != "warning":
                raise Refused("warning callout inside a list, table or caption")
        if tag in LISTS:
            self.list(element, tag, attrs)
            return
        if tag in ("li", "dt", "dd") and self.lists and (
                (tag == "li") == (self.lists[-1].kind in ("ul", "ol", "menu"))):
            self.item(element, tag, attrs)
            return
        if tag == "table" and not any(s.matches(tag, attrs) for s in self.rule.layout):
            self.table(element, attrs)
            return
        if tag == "pre":
            self.flush()
            self.raw = []
            self.children(element)
            text = re.sub(r"\r\n?", "\n", "".join(self.raw))
            self.raw, self.pending = None, []
            text = (text[1:] if text.startswith("\n") else text).rstrip(WS)
            if text:
                self.emit(text)
            return
        if tag in BLOCKS:
            self.flush()
            self.children(element)
            self.flush()
            return
        self.children(element)

    def container(self, element, kind="warning"):
        """A callout, table cell or caption: its content becomes lines."""
        saved = (self.lines, self.owner, self.items_open, self.lists, self.sink)
        self.lines, self.owner, self.items_open, self.lists, self.sink = [], Owner(0), 0, [], kind
        self.pending = []
        self.children(element)
        self.flush()
        lines = self.lines
        self.lines, self.owner, self.items_open, self.lists, self.sink = saved
        if kind == "warning":
            if lines:
                self.blocks.append(("warning", lines))
            return None
        return render_lines(lines)

    def list(self, element, tag, attrs):
        self.flush()
        top = self.lines is None
        if top:
            saved = (self.lines, self.owner, self.items_open, self.jump, self.sink)
            self.lines, self.owner, self.items_open, self.jump, self.sink = [], Owner(0), 0, Jump(), "list"
        else:
            self.emit_pending()
            if self.jump_item is not None:
                self.jump.ok = False
        if tag == "ol" and "reversed" in attrs:
            raise Refused("reversed ordered list")
        state = ListState(tag, self.items_open, html_int(attrs.get("start"), 1), attrs.get("type") or "1")
        outer = self.owner
        self.owner = Owner(state.depth)
        self.lists.append(state)
        self.children(element)
        self.flush()
        self.lists.pop()
        self.owner = outer
        if top:
            lines, jump = self.lines, self.jump
            self.lines, self.owner, self.items_open, self.jump, self.sink = saved
            self.blocks.append(("list", lines, jump.ok and jump.items > 0, jump.links))

    def item(self, element, tag, attrs):
        state = self.lists[-1]
        self.flush()
        if tag == "li":
            if state.kind == "ol":
                state.counter = html_int(attrs.get("value"), state.counter)
                marker = ol_marker(state.counter, state.style)
                state.counter += 1
            else:
                marker = BULLET
            depth = state.depth
        else:
            marker, depth = "", state.depth + (tag == "dd")
        tracked = self.jump is not None and len(self.lists) == 1
        if tracked:
            self.jump_item = JumpItem()
        outer = self.owner
        self.owner = Owner(depth, marker)
        self.items_open += 1
        self.children(element)
        self.flush()
        self.emit_pending()
        self.items_open -= 1
        self.owner = outer
        if tracked:
            item, self.jump_item = self.jump_item, None
            self.jump.items += 1
            self.jump.ok &= item.links == 1 and item.fragment and not item.outside
            self.jump.links.append((plain("".join(item.text)), item.href))

    def table(self, element, attrs):
        if self.lines is not None:
            raise Refused("table inside a list, callout or table")
        if (attrs.get("role") or "").strip().lower() in ("presentation", "none"):
            raise Refused("layout table (role=presentation)")
        self.flush()
        caption, groups, implied = None, {"thead": [], "tbody": [], "tfoot": []}, None

        def stray(text):
            if (text or "").strip(WS):
                raise Refused("text outside table cells")

        def row(tr):
            cells = []
            stray(tr.text)
            for cell in tr:
                if isinstance(cell.tag, str) and self.kept(cell):
                    if cell.tag not in ("td", "th"):
                        raise Refused(f"<{cell.tag}> inside a table row")
                    span = (max(1, min(1000, html_int(cell.get("colspan"), 1))),
                            max(0, min(65534, html_int(cell.get("rowspan"), 1))))
                    cells.append((self.container(cell, "cell"), *span))
                stray(cell.tail)
            return cells

        stray(element.text)
        for child in element:
            tag = child.tag
            if isinstance(tag, str) and self.kept(child):
                if tag == "caption":
                    caption = self.container(child, "caption") or None
                elif tag in ("thead", "tbody", "tfoot"):
                    stray(child.text)
                    implied, group = None, []
                    groups[tag].append(group)
                    for tr in child:
                        if isinstance(tr.tag, str) and self.kept(tr):
                            if tr.tag != "tr":
                                raise Refused(f"<{tr.tag}> inside a table section")
                            group.append(row(tr))
                        stray(tr.tail)
                elif tag == "tr":
                    if implied is None:          # rows straight inside the table: one implied body group
                        implied = []
                        groups["tbody"].append(implied)
                    implied.append(row(child))
                elif tag not in ("colgroup", "col"):
                    raise Refused(f"<{tag}> directly inside a table")
            stray(child.tail)
        self.pending = []
        self.blocks.append(("table", caption, tree_grid(groups["thead"] + groups["tbody"] + groups["tfoot"])))


def anchor_before(heading):
    """The id and name of an empty link right before a heading, with only white space between (CDC's
    "onThisPageAnchor"): a link to it lands on the heading."""
    node, between = heading.getprevious(), []
    while node is not None and not isinstance(node.tag, str):     # comments
        between.append(node.tail or "")
        node = node.getprevious()
    if node is None or node.tag != "a" or any(isinstance(child.tag, str) for child in node) or "".join(
            [node.text or ""] + [child.tail or "" for child in node]).strip(WS):
        return set()                     # not a link, or one that holds text or an element (a comment is neither)
    if "".join([node.tail or ""] + between).strip(WS):
        return set()
    return {value for value in (node.get("id"), node.get("name")) if value}


def textless_between(node, top):
    """True when an element between node and top (top included) never holds page text (TEXTLESS)."""
    while node is not None and node is not top:
        node = node.getparent()
        if node is not None and node.tag in TEXTLESS:
            return True
    return False


def dropped_text(element):
    """All text inside a left-out element (not inside script, style, template and the like), blocks kept apart, with
    the text of each link in it."""
    got = Gathered()

    def walk(node):
        link = node.tag == "a" and node.get("href") is not None
        if link:
            got.open_link(node.get("href"))
        if node.text:
            got.add(node.text)
        for child in node:
            if isinstance(child.tag, str) and (child.tag in VOID or child.tag not in TEXTLESS):
                # (what libxml2 nests inside a void element follows it in HTML: it is read, as text after it)
                gap = child.tag in BLOCKS or child.tag == "br"
                got.add(" " if gap else "")
                walk(child)
                got.add(" " if gap else "")
            if child.tail:
                got.add(child.tail)
        if link:
            got.link = None
    walk(element)
    return got


def tree_grid(groups):
    """HTML's table model: each cell takes the first free slot; spans fill every slot they cover, never past the end
    of the cell's row group (thead, tbody, tfoot); rowspan="0" reaches that end."""
    taken = {}
    width = top = 0
    for rows in groups:
        for r, cells in enumerate(rows):
            c = 0
            for text, colspan, rowspan in cells:
                while (top + r, c) in taken:
                    c += 1
                down = min(rowspan or len(rows), len(rows) - r)
                for dr in range(down):
                    for dc in range(colspan):
                        taken[(top + r + dr, c + dc)] = text
                c += colspan
                width = max(width, c)
        top += len(rows)
    width = max([width] + [c + 1 for _, c in taken])
    return [[taken.get((r, c), "") for c in range(width)] for r in range(top)]


def lxml_blocks(data, rule, charset=None):
    try:
        from lxml import etree, html as lxml_html
    except ImportError as error:
        raise Refused("lxml is not installed: run with tools/.venv-docling/Scripts/python -I") from error
    try:
        parser = lxml_html.HTMLParser(encoding=charset) if charset else None
        root = lxml_html.document_fromstring(data, parser=parser)
    except (etree.ParserError, ValueError, LookupError) as error:
        raise Refused(f"lxml could not parse the page: {error}") from error
    return TreeWalk(rule).page(root)


def html5lib_blocks(data, rule, charset=None):
    """The third extraction: html5lib's WHATWG tree (its own decoder, tokenizer and tree construction), read by the
    first extraction's walk. The response charset, when recorded, is its transport encoding; no guessing."""
    try:
        import html5lib
    except ImportError as error:
        raise Refused("html5lib is not installed: run with tools/.venv-docling/Scripts/python -I") from error
    parser = html5lib.HTMLParser(tree=html5lib.getTreeBuilder("lxml"), namespaceHTMLElements=False)
    options = {"useChardet": False}
    if charset:
        options["transport_encoding"] = charset
    try:
        with warnings.catch_warnings():  # html5lib's DataLossWarning (e.g. U+000C in text): what is lost shows in
            warnings.simplefilter("ignore")   # the rows, and any row difference fails the page
            root = parser.parse(data, **options).getroot()
    except (ValueError, LookupError) as error:
        raise Refused(f"html5lib could not parse the page: {error}") from error
    for element in root.iter():
        if isinstance(element.tag, str) and element.tag.startswith("{"):
            element.tag = element.tag.split("}", 1)[1].lower()     # SVG and MathML: local names, as the others
    return TreeWalk(rule).page(root)


# ---------------------------------------------------------------------------------------------------------------
# Second extraction: CPython's html.parser events, one pass, our own open-element stack (no tree, no tail).

META_CHARSET = re.compile(rb"<meta[^>]*?charset[ \t\n\r\f]*=[ \t\n\r\f]*[\"']?[ \t\n\r\f]*([A-Za-z0-9._:-]+)", re.I)
# Tags whose start closes an open <p> (HTML's "close a p element" list).
P_CLOSERS = {"address", "article", "aside", "blockquote", "center", "details", "dialog", "dir", "div", "dl",
             "fieldset", "figcaption", "figure", "footer", "header", "hgroup", "main", "menu", "nav", "ol", "p",
             "section", "summary", "ul", "pre", "listing", "form", "li", "dt", "dd", "table", "hr", "xmp",
             "plaintext"} | HEADINGS
SCOPE = {"applet", "caption", "html", "table", "td", "th", "marquee", "object", "template"}


def decode(data, charset=None):
    """The page's own encoding: a byte order mark, else <meta charset> in the first 1024 bytes, else UTF-8."""
    if data.startswith(b"\xef\xbb\xbf"):
        return data[3:].decode("utf-8")
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16")
    found = META_CHARSET.search(data[:1024])
    name = charset or (found[1].decode("ascii") if found else "utf-8")
    try:
        name = codecs.lookup(name).name
    except LookupError as error:
        raise Refused(f"unknown character encoding {name!r}") from error
    if name in ("latin-1", "iso8859-1", "ascii"):
        name = "cp1252"                  # the WHATWG Encoding Standard's label for these
    try:
        return data.decode(name)
    except UnicodeDecodeError as error:
        raise Refused(f"the page is not valid {name}: {error}") from error


@dataclass
class Frame:
    tag: str
    role: str = "inline"
    region: bool = False
    skipped: bool = False
    state: object = None
    dropped: str | None = None     # the rule that left this element out, when its text is being collected
    textless: bool = False         # inside a left-out region: an element whose text is not page text
    gap: bool = False              # inside left-out or outside text: a block, which keeps its text apart
    media: dict | None = None      # a skipped video or audio: its note, which takes the host of a later <source>
    token: int | None = None       # set once a heading in this element opens a section: its end is a block
    link: bool = False             # a link inside left-out or outside text: its text is gathered apart
    hides: bool = False            # outside the content regions: an element whose text the reader does not see
    cut: bool = False              # outside the content regions: a landmark, which ends one outside note
    svg: int | None = None         # a left-out <svg>: where its text starts in the left-out text
    inline: bool = False           # a left-out region that starts after kept text in the same line
    anchor: tuple | None = None    # a link: (its id and name, the text and tag counts when it opened)
    mute: bool = False             # a textless element inside a left-out region: media inside it are not noted
    opened: tuple | None = None    # a kept link or possible footnote mark: (what inline_open returned, attributes)


@dataclass
class Sink:
    kind: str
    index: int
    lines: list = field(default_factory=list)


@dataclass
class TableState:
    caption: str | None = None
    head: list = field(default_factory=list)       # row groups, each a list of rows
    body: list = field(default_factory=list)
    foot: list = field(default_factory=list)
    group: list | None = None
    implied: list | None = None    # rows straight inside the table: one implied body group
    row: list | None = None


def attributes_of(attrs):
    attributes = {}
    for name, value in attrs:
        attributes.setdefault(name, "" if value is None else value)
    return attributes


class ControlScan(HTMLParser):
    """The start tags of the page, read by html.parser before the walk: the walk needs to know, at a hidden panel,
    whether a control anywhere on the page opens it."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.controls = []

    def handle_starttag(self, tag, attrs):
        self.controls.append((tag, attributes_of(attrs)))

    handle_startendtag = handle_starttag


class StreamWalk(HTMLParser):
    def __init__(self, rule, targets=frozenset()):
        super().__init__(convert_charrefs=True)
        self.rule = rule
        self.targets = targets
        self.hits = [0] * len(rule.main)
        self.stack = []
        self.blocks = []
        self.sinks = []
        self.region = 0
        self.skip = 0
        self.out, self.space = [], False     # the current line, collapsed as it arrives
        self.out_text = False                # the current line holds a character that is not white space
        self.heading = 0
        self.heading_ids = None
        self.pre = None
        self.jump = None
        self.jump_item = None
        self.link_open = 0
        self.drop = None                     # the left-out region now open (Gathered), if it is listed
        self.drop_textless = 0
        self.pending = []                    # left-out regions after which this line has no kept text yet
        self.tokens = 0
        self.piece = Gathered()              # text outside the content regions
        self.outside_hidden = 0
        self.anchor = None                   # an empty link that just closed: the ids it names
        self.seen = [0, 0]                   # text and start tags seen so far
        self.anchor_before = None
        self.mute = 0                        # open textless elements inside left-out regions
        self.collect = []                    # open links and footnote marks: the text each has shown so far
        self.heading_notes = []              # notes made inside an open heading: they follow its heading block

    def note(self, note):
        (self.heading_notes if self.heading else self.blocks).append(("note", note))

    def media_note(self, frame, tag, attributes):
        note = media_note(tag, attributes)
        self.blocks.append(("note", note))
        if tag in ("video", "audio") and not any(collapsed(attributes.get(n)) for n in ("src", "data", "data-src")):
            frame.media = note                  # its host comes from its first <source src>, if any

    def end_piece(self):
        text = self.piece.text()
        if text:
            self.blocks.append(("dropped", "outside content", text, self.piece.info()))
        self.piece = Gathered()

    def line_has_text(self):
        if self.pre is not None:
            return any(part.strip(WS) for part in self.pre)
        return self.out_text

    # tokens -----------------------------------------------------------------------------------------------
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)        # HTML ignores the slash on non-void elements

    def handle_starttag(self, tag, attrs):
        attributes = attributes_of(attrs)
        anchor, self.anchor = self.anchor, None
        self.seen[1] += 1
        depth = len(self.stack)
        self.implied_end(tag)
        self.anchor_before = anchor if len(self.stack) == depth else None
        self.anchor = None
        hit = False
        for i, rule in enumerate(self.rule.main):
            if rule.matches(tag, attributes):
                self.hits[i] += 1
                hit = True
        frame = Frame(tag)
        if tag == "a":
            frame.anchor = ({value for value in (attributes.get("id"), attributes.get("name")) if value},
                            tuple(self.seen))
        if self.heading_ids is not None:        # an open heading: the ids a link to it may name
            self.heading_ids.update(value for value in (attributes.get("id"),
                                                        attributes.get("name") if tag == "a" else None) if value)
        if tag == "source" and collapsed(attributes.get("src")):
            for open_frame in self.stack:       # each open video or audio still waiting for its first <source src>
                if open_frame.media is not None:
                    if host_of(attributes["src"]):
                        open_frame.media["host"] = host_of(attributes["src"])
                    open_frame.media = None
        if self.skip:
            frame.role = "hidden"
            if tag in MEDIA and tag != "svg" and not self.mute:   # media inside a left-out region are noted too
                self.media_note(frame, tag, attributes)
            if tag in TEXTLESS:
                frame.mute = True
                self.mute += 1
            if self.drop is not None:
                if tag in TEXTLESS:
                    frame.textless = True
                    self.drop_textless += 1
                elif not self.drop_textless:
                    if tag in BLOCKS or tag == "br":
                        frame.gap = True
                        self.drop.add(" ")
                    self.gather_start(frame, tag, attributes)
        elif not self.region and not hit:
            frame.role = "outside"
            self.outside_start(frame, tag, attributes)
        else:
            if not self.region:
                self.end_piece()
                frame.region = True
                self.region += 1
            rule = left_out(tag, attributes, self.rule, self.targets)
            if rule:
                frame.skipped, frame.role = True, "hidden"
                self.skip += 1
                if tag in MEDIA and tag != "svg":
                    self.media_note(frame, tag, attributes)
                if tag in TEXTLESS:
                    frame.mute = True
                    self.mute += 1
                if tag not in TEXTLESS:
                    frame.dropped, self.drop, self.drop_textless = rule, Gathered(), 0
                    frame.inline = self.line_has_text()
                    self.gather_start(frame, tag, attributes)
            else:
                self.start(frame, tag, attributes)
        if tag in VOID:
            self.end_frame(frame)
        else:
            self.stack.append(frame)

    def gather_start(self, frame, tag, attributes):
        """An element inside left-out text that is being gathered: links and inline SVGs are tracked."""
        if tag == "a" and "href" in attributes:
            frame.link = True
            self.drop.open_link(attributes["href"])
        if tag == "svg":
            frame.svg, frame.state = len(self.drop.parts), attributes

    def outside_start(self, frame, tag, attributes):
        if self.outside_hidden or tag in HIDES_OUTSIDE or page_hides(tag, attributes, self.rule, self.targets):
            frame.hides = True
            self.outside_hidden += 1
            return
        if tag in OUTSIDE_BREAKS:
            frame.cut = True
            self.end_piece()
        elif tag in BLOCKS or tag == "br":
            frame.gap = True
            self.piece.add(" ")
        if tag == "a" and "href" in attributes:
            frame.link = True
            self.piece.open_link(attributes["href"])

    def handle_endtag(self, tag):
        self.anchor = None
        if tag in VOID:
            return
        barriers = {"li": SCOPE | {"ul", "ol", "menu"}, "dt": SCOPE | {"dl"}, "dd": SCOPE | {"dl"},
                    "td": {"table", "html"}, "th": {"table", "html"}, "tr": {"table", "html"},
                    "thead": {"table", "html"}, "tbody": {"table", "html"}, "tfoot": {"table", "html"},
                    "caption": {"table", "html"}, "table": {"html"}}.get(tag, SCOPE)
        for index in range(len(self.stack) - 1, -1, -1):
            open_tag = self.stack[index].tag
            if open_tag == tag:
                if tag not in BLOCKS and any(f.tag in BLOCKS for f in self.stack[index + 1:]):
                    # An inline end tag never closes the blocks opened inside it (as HTML's adoption agency).
                    self.end_frame(self.stack[index])
                    del self.stack[index]
                    return
                while len(self.stack) > index:
                    self.pop_frame()
                return
            if open_tag in barriers:
                return

    def handle_data(self, data):
        if data.strip(WS):
            self.seen[0] += 1
            self.anchor = None
        if not self.region:
            if not self.outside_hidden:
                self.piece.add(data)
            return
        if self.skip:
            if self.drop is not None and not self.drop_textless:
                self.drop.add(data)
            return
        for pieces in self.collect:
            pieces.append(data)
        if self.pending and data.strip(WS):
            for info in self.pending:           # kept text after a drop, in the same line: the drop is a cut
                info["inline"] = True
            self.pending = []
        if self.pre is not None:
            self.pre.append(data)
            return
        if self.jump_item is not None and self.link_open:
            self.jump_item.text.append(data)
        if data.strip(WS):
            if self.in_table_structure():
                raise Refused("text outside table cells")
            if self.jump_item is not None and not self.link_open:
                self.jump_item.outside = True
            elif self.jump is not None and self.jump_item is None:
                self.jump.ok = False
        for ch in data:
            if ch in WS:
                self.space = True
            else:
                if self.space and self.out and self.out[-1] != "\n":
                    self.out.append(" ")
                self.space = False
                self.out.append(ch)
                self.out_text = True

    def close(self):
        super().close()
        while self.stack:
            self.pop_frame()
        self.end_piece()

    # structure --------------------------------------------------------------------------------------------
    def pop_frame(self):
        """Close the innermost element: its last line is written while it is still open, then it leaves."""
        self.end_frame(self.stack[-1])
        self.stack.pop()

    def close_open(self, targets, barriers):
        for index in range(len(self.stack) - 1, -1, -1):
            open_tag = self.stack[index].tag
            if open_tag in targets:
                while len(self.stack) > index:
                    self.pop_frame()
                return
            if open_tag in barriers:
                return

    def implied_end(self, tag):
        if tag in HEADINGS and self.stack and self.stack[-1].tag in HEADINGS:
            self.pop_frame()
        if tag in P_CLOSERS:
            self.close_open({"p"}, SCOPE | {"button"})
        if tag == "li":
            self.close_open({"li"}, SCOPE | {"ul", "ol", "menu"})
        elif tag in ("dt", "dd"):
            self.close_open({"dt", "dd"}, SCOPE | {"dl"})
        elif tag in ("td", "th"):
            self.close_open({"td", "th"}, {"tr", "table", "html"})
        elif tag == "tr":
            self.close_open({"tr"}, {"table", "thead", "tbody", "tfoot", "html"})
        elif tag in ("thead", "tbody", "tfoot"):
            self.close_open({"thead", "tbody", "tfoot"}, {"table", "html"})

    def in_table_structure(self):
        for frame in reversed(self.stack):
            if frame.role in ("table", "group", "tr"):
                return True
            if frame.role in ("cell", "caption"):
                return False
        return False

    def nearest_list(self):
        floor = self.sinks[-1].index if self.sinks else 0
        for frame in reversed(self.stack[floor:]):
            if frame.role == "list":
                return frame
        return None

    def owner(self):
        floor = self.sinks[-1].index
        for frame in reversed(self.stack[floor:]):
            if frame.role == "item":
                return frame.state
            if frame.role == "list":
                return {"depth": frame.state.depth, "marker": ""}
        return {"depth": 0, "marker": ""}

    # lines ------------------------------------------------------------------------------------------------
    def take(self):
        text = "".join(self.out).strip("\n")
        self.out, self.space, self.out_text, self.pending = [], False, False, []
        return text

    def flush(self):
        if self.heading:
            self.space = True
            return
        text = self.take()
        if text:
            self.emit(text)

    def emit(self, text):
        if not self.sinks:
            self.blocks.append(("prose", text))
            return
        owner = self.owner()
        self.sinks[-1].lines.append([owner["depth"], owner["marker"], text])
        owner["marker"] = ""

    def emit_pending(self):
        if self.sinks:
            owner = self.owner()
            if owner["marker"]:
                self.sinks[-1].lines.append([owner["depth"], owner["marker"], ""])
                owner["marker"] = ""

    def push_sink(self, kind):
        self.sinks.append(Sink(kind, len(self.stack)))
        self.pending = []

    # roles ------------------------------------------------------------------------------------------------
    def start(self, frame, tag, attrs):
        opened = inline_open(self, tag, attrs, self.pre if self.pre is not None else self.out)
        if opened:
            frame.opened = (opened, attrs)
        if tag == "img":
            self.note(image_note(attrs))
            if self.jump_item is not None:
                self.jump.ok = False
            return
        if tag == "br":
            if self.pre is not None:
                self.pre.append("\n")
            elif self.heading:
                self.space = True
            else:
                self.out.append("\n")
                self.space = False
            return
        if tag == "a" and self.jump_item is not None:
            self.jump_item.links += 1
            self.jump_item.href = attrs.get("href") or ""
            self.jump_item.fragment = self.jump_item.href.startswith("#")
            frame.role = "link"
            self.link_open += 1
        if tag in VOID:
            if tag == "hr" and not self.heading:
                self.flush()
            return
        if self.heading or self.pre is not None:
            if tag in BLOCKS and self.heading:
                self.space = True
                frame.role = "gap"
            return
        if tag in HEADINGS and not self.sinks:
            self.flush()
            frame.role = "heading"
            self.heading = int(tag[1])
            parent = None if frame.region else self.stack[-1]
            if parent is not None and parent.token is None:
                self.tokens += 1
                parent.token = self.tokens
            frame.state = parent.token if parent is not None else None
            self.heading_ids = ({attrs["id"]} if attrs.get("id") else set()) | (self.anchor_before or set())
        elif is_warning(tag, attrs) and not self.sinks:
            self.flush()
            frame.role = "warning"
            self.push_sink("warning")
        elif is_warning(tag, attrs) and self.sinks[-1].kind != "warning":
            raise Refused("warning callout inside a list, table or caption")
        elif tag in LISTS:
            self.flush()
            if not self.sinks:
                self.sinks.append(Sink("list", len(self.stack)))
                self.jump = Jump()
                depth = 0
            else:
                self.emit_pending()
                if self.jump_item is not None:
                    self.jump.ok = False
                floor = self.sinks[-1].index
                depth = sum(1 for f in self.stack[floor:] if f.role == "item")
            if tag == "ol" and "reversed" in attrs:
                raise Refused("reversed ordered list")
            frame.role = "list"
            frame.state = ListState(tag, depth, html_int(attrs.get("start"), 1), attrs.get("type") or "1")
        elif tag in ("li", "dt", "dd") and self.list_takes(tag):
            self.flush()
            owner = self.nearest_list()
            state = owner.state
            if tag == "li":
                if state.kind == "ol":
                    state.counter = html_int(attrs.get("value"), state.counter)
                    marker = ol_marker(state.counter, state.style)
                    state.counter += 1
                else:
                    marker = BULLET
                depth = state.depth
            else:
                marker, depth = "", state.depth + (tag == "dd")
            frame.role = "item"
            frame.state = {"depth": depth, "marker": marker}
            if self.jump is not None and self.stack[self.sinks[-1].index] is owner:
                self.jump_item = JumpItem()
                frame.state["tracked"] = True
        elif tag == "table" and any(s.matches(tag, attrs) for s in self.rule.layout):
            self.flush()                 # a layout table: its rows and cells are read as plain blocks
            frame.role = "block"
        elif tag == "table":
            if self.sinks:
                raise Refused("table inside a list, callout or table")
            if (attrs.get("role") or "").strip().lower() in ("presentation", "none"):
                raise Refused("layout table (role=presentation)")
            self.flush()
            frame.role, frame.state = "table", TableState()
        elif self.in_table_structure() or tag in ("caption", "thead", "tbody", "tfoot", "tr", "td", "th"):
            self.table_part(frame, tag, attrs)
        elif tag == "pre":
            self.flush()
            frame.role = "pre"
            self.pre = []
        elif tag in BLOCKS:
            self.flush()
            frame.role = "block"

    def list_takes(self, tag):
        owner = self.nearest_list()
        return owner is not None and (tag == "li") == (owner.state.kind in ("ul", "ol", "menu"))

    def table_part(self, frame, tag, attrs):
        table = next((f for f in reversed(self.stack) if f.role == "table"), None)
        if table is None or not self.in_table_structure():
            if tag in BLOCKS:            # a stray table part outside a table: an ordinary block
                self.flush()
                frame.role = "block"
            return
        state = table.state
        if tag == "caption":
            frame.role = "caption"
            self.push_sink("caption")
        elif tag in ("thead", "tbody", "tfoot"):
            frame.role = "group"
            state.group, state.implied = [], None
            {"thead": state.head, "tbody": state.body, "tfoot": state.foot}[tag].append(state.group)
        elif tag == "tr":
            frame.role = "tr"
            state.row = []
            if state.group is None:
                if state.implied is None:
                    state.implied = []
                    state.body.append(state.implied)
                state.implied.append(state.row)
            else:
                state.group.append(state.row)
        elif tag in ("td", "th"):
            if state.row is None:
                raise Refused("table cell outside a row")
            frame.role = "cell"
            frame.state = (max(1, min(1000, html_int(attrs.get("colspan"), 1))),
                           max(0, min(65534, html_int(attrs.get("rowspan"), 1))))
            self.push_sink("cell")
        elif tag in ("colgroup", "col"):
            frame.role = "ignored"
        else:
            raise Refused(f"<{tag}> inside a table outside its cells")

    def end_frame(self, frame):
        role = frame.role
        if frame.anchor is not None and frame.anchor[1] == tuple(self.seen):
            self.anchor = frame.anchor[0]       # an empty link (no text, no element inside)
        if role == "outside":
            if frame.hides:
                self.outside_hidden -= 1
            if frame.link:
                self.piece.link = None
            if frame.cut:
                self.end_piece()
            elif frame.gap:
                self.piece.add(" ")
            return
        if role == "link":
            self.link_open -= 1
        elif role == "heading":
            self.heading = 0
            ids, self.heading_ids = sorted(self.heading_ids), None
            self.blocks.append(("heading", int(frame.tag[1]), self.take(), ids, frame.state))
            self.blocks.extend(self.heading_notes)
            self.heading_notes = []
        elif role == "gap":
            self.space = True
        elif role == "warning":
            self.flush()
            sink = self.sinks.pop()
            if sink.lines:
                self.blocks.append(("warning", sink.lines))
        elif role == "list":
            self.flush()
            if self.sinks and self.sinks[-1].kind == "list" and self.sinks[-1].index == len(self.stack) - 1:
                sink, jump = self.sinks.pop(), self.jump
                self.jump = None
                self.blocks.append(("list", sink.lines, jump.ok and jump.items > 0, jump.links))
        elif role == "item":
            self.flush()
            self.emit_pending()
            if frame.state.get("tracked"):
                item, self.jump_item = self.jump_item, None
                self.jump.items += 1
                self.jump.ok &= item.links == 1 and item.fragment and not item.outside
                self.jump.links.append((plain("".join(item.text)), item.href))
        elif role in ("cell", "caption"):
            self.flush()
            sink = self.sinks.pop()
            table = next(f for f in reversed(self.stack) if f.role == "table").state
            if role == "caption":
                table.caption = render_lines(sink.lines) or None
            else:
                table.row.append((render_lines(sink.lines), *frame.state))
        elif role == "group":
            table = next(f for f in reversed(self.stack) if f.role == "table").state
            table.group = None
        elif role == "tr":
            table = next(f for f in reversed(self.stack) if f.role == "table").state
            table.row = None
        elif role == "table":
            state = frame.state
            self.pending = []
            self.blocks.append(("table", state.caption, stream_grid(state.head + state.body + state.foot)))
        elif role == "pre":
            text = "".join(self.pre).replace("\r\n", "\n").replace("\r", "\n")
            self.pre, self.pending = None, []
            if text[:1] == "\n":
                text = text[1:]
            text = text.rstrip(WS)
            if text:
                self.emit(text)
        elif role == "block":
            self.flush()
        if frame.opened:
            inline_close(self, *frame.opened, self.pre if self.pre is not None else self.out)
        if frame.token is not None:              # the end of a container that holds a section heading
            self.blocks.append(("end", frame.token))
        if frame.textless:
            self.drop_textless -= 1
        if frame.mute:
            self.mute -= 1
        if frame.gap and self.drop is not None:
            self.drop.add(" ")
        if frame.link and self.drop is not None:
            self.drop.link = None
        if frame.svg is not None and self.drop is not None and plain("".join(self.drop.parts[frame.svg:])):
            self.blocks.append(("note", media_note("svg", frame.state)))
        if frame.dropped:
            text = self.drop.text()
            if not (frame.tag == "svg" and not text):
                info = self.drop.info(inline=frame.inline)
                self.blocks.append(("dropped", frame.dropped, text, info))
                if not frame.inline:
                    self.pending.append(info)
            self.drop = None
        if frame.skipped:
            self.skip -= 1
        if frame.region:
            self.flush()
            self.region -= 1


def stream_grid(groups):
    """The same table model, built row by row with a carry list of cells still spanning down; the carry list ends
    with each row group."""
    grid = []
    for rows in groups:
        carry = []      # per column: [rows left, text]
        total = len(rows)
        for r, cells in enumerate(rows):
            line = []
            queue = list(cells)
            column = 0
            while queue or column < len(carry):
                if column < len(carry) and carry[column][0] > 0:
                    line.append(carry[column][1])
                    carry[column][0] -= 1
                    column += 1
                    continue
                if not queue:
                    line.append(None)
                    column += 1
                    continue
                text, colspan, rowspan = queue.pop(0)
                down = min(rowspan if rowspan else total - r, total - r) - 1
                for k in range(colspan):
                    while len(carry) <= column + k:
                        carry.append([0, ""])
                    carry[column + k] = [down, text]
                    line.append(text)
                column += colspan
            grid.append(line)
    width = max([len(line) for line in grid] + [0])
    while width and all(len(line) < width or line[width - 1] is None for line in grid):
        width -= 1
    return [[("" if cell is None else cell) for cell in (line + [None] * width)[:width]] for line in grid]


def stream_blocks(data, rule, charset=None):
    text = decode(data, charset)
    scan = ControlScan()
    scan.feed(text)
    scan.close()
    walk = StreamWalk(rule, disclosure_targets(scan.controls))
    walk.feed(text)
    walk.close()
    missing = [r.text for r, n in zip(rule.main, walk.hits) if not n]
    if missing:
        raise Refused(f"content selector matched nothing: {', '.join(missing)}")
    return walk.blocks


# ---------------------------------------------------------------------------------------------------------------
# The parse check and the page result.

FIELDS = ("kind", "path", "text", "items", "cells", "caption")


def excerpt(text, at, span=40):
    return text[max(0, at - span):at + span]


def field_difference(index, name, a, b):
    out = {"row": index, "field": name}
    if name == "text" and isinstance(a, str) and isinstance(b, str):
        at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        out.update(offset=at, first=excerpt(a, at), second=excerpt(b, at))
    elif name in ("cells", "items") and isinstance(a, list) and isinstance(b, list):
        if name == "cells":
            spot = next(((r, c) for r in range(max(len(a), len(b))) for c in
                         range(max(len(a[r]) if r < len(a) else 0, len(b[r]) if r < len(b) else 0))
                         if (a[r][c] if r < len(a) and c < len(a[r]) else None) !=
                         (b[r][c] if r < len(b) and c < len(b[r]) else None)), None)
            out.update(cell=spot, shape=[[len(r) for r in a], [len(r) for r in b]])
            if spot:
                r, c = spot
                out.update(first=a[r][c] if r < len(a) and c < len(a[r]) else None,
                           second=b[r][c] if r < len(b) and c < len(b[r]) else None)
        else:
            at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            out.update(item=at, counts=[len(a), len(b)], first=a[at] if at < len(a) else None,
                       second=b[at] if at < len(b) else None)
    else:
        out.update(first=a, second=b)
    return out


def compare(first, second, limit=20, between="first, second"):
    """Every difference between two extractions' rows and notes; empty when they agree exactly."""
    rows_a, notes_a = first
    rows_b, notes_b = second
    keys_a = [json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows_a]
    keys_b = [json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows_b]
    out = []
    matcher = difflib.SequenceMatcher(None, keys_a, keys_b, autojunk=False)
    for op, a0, a1, b0, b1 in matcher.get_opcodes():
        if op == "equal":
            continue
        for k in range(max(a1 - a0, b1 - b0)):
            a = rows_a[a0 + k] if a0 + k < a1 else None
            b = rows_b[b0 + k] if b0 + k < b1 else None
            if a is None or b is None:
                out.append({"between": between, "row": a0 + k if a else b0 + k, "field": "row",
                            "only": "first" if a else "second", "kind": (a or b)["kind"],
                            "path": (a or b)["path"], "text": (a or b)["text"][:120]})
                continue
            out.extend(dict(field_difference(a0 + k, name, a.get(name), b.get(name)), between=between)
                       for name in FIELDS if a.get(name) != b.get(name))
    if notes_a != notes_b:
        at = next((i for i, (x, y) in enumerate(zip(notes_a, notes_b)) if x != y), min(len(notes_a), len(notes_b)))
        out.append({"between": between, "field": "notes", "note": at, "first": notes_a[at] if at < len(notes_a) else None,
                    "second": notes_b[at] if at < len(notes_b) else None})
    return out[:limit]


def parsers():
    try:
        from lxml import etree
        first = (f"lxml {'.'.join(map(str, etree.LXML_VERSION[:3]))} / "
                 f"libxml2 {'.'.join(map(str, etree.LIBXML_VERSION))}")
    except ImportError:
        first = "lxml (missing)"
    try:
        import html5lib
        third = f"html5lib {html5lib.__version__} (WHATWG parser, lxml tree, first extraction's walk)"
    except ImportError:
        third = "html5lib (missing)"
    return {"first": first, "second": f"html.parser (CPython {platform.python_version()})", "third": third}


def check(data, rule, charset=None, path="/"):
    """The three extractions, the parse check and the left-out text check: (rows, notes, differences, refusal).
    path: the page's URL path, which the reviewed allowances name."""
    results = []
    for name, extract in (("first", lxml_blocks), ("second", stream_blocks), ("third", html5lib_blocks)):
        try:
            results.append(assemble(extract(data, rule, charset), rule))
        except Refused as error:
            results.append(error)
        except Exception as error:           # a parser failure fails this page, never the whole run
            results.append(Refused(f"the {name} extraction failed: {type(error).__name__}: {error}"))
    refusals = [str(r) for r in results if isinstance(r, Exception)]
    if refusals:
        return None, None, [], "; ".join(dict.fromkeys(refusals))
    differences = (compare(results[0], results[1], between="first, second")
                   + compare(results[0], results[2], between="first, third"))
    rows, notes = results[0]
    if differences:
        return rows, notes, differences, None
    words, cuts = [], []
    for note in notes:                   # left-out text that may change a card fails the page unless reviewed
        if note["note"] != "left out":
            continue
        found = note["safety"] if not note.get("repeats") else []
        cut = bool(note.get("inline") and note["text"] and not note["rule"].startswith("hidden "))
        if not (found or cut):
            continue
        if (path, rule_label(note), note["sha256"]) in rule.allow:
            note["allowed"] = True
            continue
        if found:
            words.append(note)
        if cut:
            cuts.append(note)
    if words or cuts:
        def listed(group, safety):
            return "; ".join(f"{n['rule']}{' ' + repr(n['heading']) if 'heading' in n else ''}"
                             f"{' (' + ', '.join(n['safety']) + ')' if safety else ''} "
                             f"sha256 {n['sha256']}: {n['text'][:80]!r}" for n in group)
        reasons = ([f"left-out text holds a safety word: {listed(words, True)}"] if words else []) + (
            [f"left-out text cut from inside kept text: {listed(cuts, False)}"] if cuts else [])
        return None, notes, [], "; ".join(reasons)
    return rows, notes, [], None


def page_rows(rows, entry, url):
    doc, digest = entry["file"], entry["sha256"]
    return [dict(row, doc=doc, sha256=digest, url=url, format="html", pages=[1], printed=[None], boxes=[],
                 ocr=False) for row in rows]


def validate(rows, entry):
    """pack.py's own row checks, unchanged. It needs an overlap label per row; those are assigned later by
    overlap.py, so a placeholder label is used here only to reach the row checks, and nothing from it is kept."""
    doc, digest = entry["file"], entry["sha256"]
    labels = {pack.section_id(r): {"doc": doc, "sha256": digest, "label": "only-source"} for r in rows}
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "rows.jsonl"
        path.write_bytes(b"".join(pack.json_bytes(r) + b"\n" for r in rows))
        for _ in pack.checked_sections(path, doc, digest, entry, labels, {}, {}):
            pass


def snapshot(entry, register_dir, files_dir):
    name = entry.get("file") or ""
    candidates = []
    if name:
        try:
            candidates.append(register_dir / pack.contained(register_dir, name))
        except ValueError:
            pass
        candidates.append(files_dir / Path(name).name)
    digest = entry.get("sha256") or ""
    candidates += [files_dir / digest, files_dir / f"{digest}.html", files_dir / f"{digest}.htm"]
    return next((path for path in candidates if path.is_file()), None)


def is_html(entry, path):
    kind = (entry.get("format") or entry.get("contentType") or "").lower()
    if "html" in kind or Path(entry.get("file") or "").suffix.lower() in (".html", ".htm"):
        return True
    if kind or path is None:
        return False
    head = path.read_bytes()[:512].lower()
    return b"<!doctype html" in head or b"<html" in head


def charset_of(entry):
    """The charset from the HTTP response, if the register recorded it (it outranks <meta> in HTML)."""
    if entry.get("charset"):
        return entry["charset"]
    found = re.search(r"charset=([A-Za-z0-9._:-]+)", entry.get("contentType") or "", re.I)
    return found[1] if found else None


def page(entry, register_dir, files_dir):
    """One register entry: (result, rows). Rows only when every check passes."""
    url = entry.get("url") or ""
    result = {"id": entry.get("id"), "url": url, "sha256": entry.get("sha256"), "status": "failed"}
    path = snapshot(entry, register_dir, files_dir)
    if path is None:
        return dict(result, reason="snapshot file not found"), None
    data = path.read_bytes()
    if pack.file_digest(path) != entry.get("sha256"):
        return dict(result, reason="snapshot SHA-256 differs from the register"), None
    try:
        rule = site_for(url)
    except Refused as error:
        return dict(result, reason=str(error)), None
    page_path = urlsplit(url).path or "/"
    result["selector"] = rule.describe(page_path)
    rows, notes, differences, refusal = check(data, rule, charset_of(entry), path=page_path)
    if notes is not None:                # every left-out region is listed, whether the page passes or not
        result.update(leftOut=[n for n in notes if n["note"] == "left out"],
                      notes=[n for n in notes if n["note"] != "left out"])
    if refusal:
        return dict(result, reason=refusal), None
    result["rows"] = len(rows)
    if differences:
        return dict(result, reason="parse check: the extractions differ", differences=differences), None
    if not rows:
        return dict(result, reason="no rows in the main content"), None
    rows = page_rows(rows, dict(entry, file=entry.get("file") or path.name), url)
    try:
        validate(rows, dict(entry, file=entry.get("file") or path.name))
    except (ValueError, KeyError, TypeError) as error:
        return dict(result, reason=f"pack.py row check: {error}"), None
    return dict(result, status="passed"), rows


def build(register_path, out, files_dir=None, only=None):
    register = json.loads(register_path.read_text(encoding="utf-8"))
    entries = register["entries"] if isinstance(register, dict) else register
    register_dir = register_path.parent
    files_dir = files_dir or register_dir / "files"
    pages, skipped = [], []
    for entry in entries:
        if only and entry.get("id") not in only:
            continue
        path = snapshot(entry, register_dir, files_dir)
        if not is_html(entry, path):
            skipped.append({"id": entry.get("id"), "reason": "not an HTML snapshot" if path else
                            "snapshot file not found and its type is not recorded"})
            continue
        result, rows = page(entry, register_dir, files_dir)
        if rows:
            target = out / f"{entry['sha256']}.jsonl"
            pack.replace_file(target, lambda stream: stream.write(b"".join(pack.json_bytes(r) + b"\n" for r in rows)))
            result["file"] = target.name
        pages.append(result)
        print(f"{result['status'].upper()} {result['id']}: " + (result.get("reason") or f"{result['rows']} rows"),
              flush=True)
    report = {"schemaVersion": 0, "parsers": parsers(), "pages": pages, "skipped": skipped,
              "passed": sum(p["status"] == "passed" for p in pages),
              "failed": sum(p["status"] != "passed" for p in pages)}
    pack.replace_file(out / "report.json", lambda stream: stream.write(
        json.dumps(report, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"))
    print(f"{report['passed']} passed, {report['failed']} failed.")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--register", type=Path, help="source register (lay-sources-1's register.json)")
    parser.add_argument("--files", type=Path, help="snapshot folder (default: files/ beside the register)")
    parser.add_argument("--out", type=Path, help="folder for <sha256>.jsonl rows and report.json")
    parser.add_argument("--only", action="append", help="register id to run (repeatable)")
    parser.add_argument("--page", type=Path, help="check one saved page and print its rows (no register)")
    parser.add_argument("--url", help="the page's URL (with --page): picks the site's content selector")
    parser.add_argument("--charset", help="the HTTP response charset (with --page)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")       # page text is not always printable on a console
    if args.page:
        try:
            rule = site_for(args.url)
        except Refused as error:
            print(f"REFUSED: {error}", file=sys.stderr)
            return 1
        page_path = urlsplit(args.url).path or "/"
        rows, notes, differences, refusal = check(args.page.read_bytes(), rule, args.charset, path=page_path)
        print(json.dumps({"parsers": parsers(), "selector": rule.describe(page_path), "refused": refusal,
                          "differences": differences, "notes": notes, "rows": rows}, ensure_ascii=True, indent=1))
        return 0 if not refusal and not differences and rows else 1
    if not (args.register and args.out):
        parser.error("--register and --out are required (or --page with --url)")
    try:
        report = build(args.register, args.out, args.files, set(args.only) if args.only else None)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"html_tree: {error}", file=sys.stderr)
        return 1
    return 0 if report["pages"] and not report["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
