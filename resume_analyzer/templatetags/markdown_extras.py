
import re
import markdown
import bleach

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def render_ai_markdown(value):

    if not value:
        return ""

    text = str(value).replace("\r\n", "\n")

    # Remove unwanted backslashes before Markdown symbols
    text = re.sub(r'\\([#*_`>])', r'\1', text)
    text = re.sub(r'(?m)^\\-{3,}\s*$', '---', text)

    # Convert Markdown into HTML
    html = markdown.markdown(
        text,
        extensions=["extra", "sane_lists"]
    )

    # Allow only safe HTML tags
    allowed_tags = [
        "p", "br", "hr",
        "h1", "h2", "h3", "h4",
        "strong", "b", "em", "i",
        "ul", "ol", "li",
        "blockquote", "code", "pre",
        "a",
        "table", "thead", "tbody",
        "tr", "th", "td"
    ]

    allowed_attributes = {
        "a": ["href", "title"],
    }

    clean_html = bleach.clean(
        html,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=["http", "https", "mailto"],
        strip=True
    )

    return mark_safe(clean_html)
