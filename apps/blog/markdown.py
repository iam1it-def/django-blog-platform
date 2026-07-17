"""Markdown rendering with a conservative HTML sanitisation pass.

Article bodies are authored in Markdown and cached as HTML on write, so the
read path never pays the rendering cost. Because the rendered output is stored
and later served verbatim, we sanitise it to keep user-supplied HTML safe.
"""
import bleach
import markdown as md

ALLOWED_TAGS = [
    "p", "br", "hr", "blockquote", "pre", "code", "span", "div",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "dl", "dt", "dd",
    "strong", "em", "b", "i", "u", "s", "del", "mark", "sup", "sub",
    "a", "img", "figure", "figcaption",
    "table", "thead", "tbody", "tr", "th", "td",
]

ALLOWED_ATTRIBUTES = {
    "a": ["href", "title", "rel", "target"],
    "img": ["src", "alt", "title", "width", "height", "loading"],
    "code": ["class"],
    "span": ["class"],
    "div": ["class"],
    "td": ["align"],
    "th": ["align"],
}

_MARKDOWN_EXTENSIONS = [
    "extra",
    "codehilite",
    "sane_lists",
    "toc",
    "nl2br",
]


def render_markdown(raw: str) -> str:
    """Convert Markdown to sanitised HTML."""
    html = md.markdown(
        raw or "",
        extensions=_MARKDOWN_EXTENSIONS,
        output_format="html5",
    )
    cleaned = bleach.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True,
    )
    return bleach.linkify(cleaned)
