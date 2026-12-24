"""Saved report URL fields stay visible without enabling non-web links."""
from html.parser import HTMLParser
import pytest
from wcag_auditor.reporter import Reporter


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.hrefs = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.append(dict(attrs).get('href'))


@pytest.mark.parametrize('url', [
    'javascript:alert(1)', 'JaVaScRiPt:alert(1)', 'java\nscript:alert(1)',
    'data:text/html,<script>alert(1)</script>', 'file:///tmp/example',
    '//example.invalid/report', 'http://[',
])
def test_html_saved_report_unsafe_urls_are_text(url):
    report = Reporter({
        'base_url': url, 'pages_audited': 1,
        'violations': [{'page_url': url, 'page_title': 'Violation page'}],
        'manual_reviews': [{'page_url': url, 'page_title': 'Review page'}],
    }).generate('html')
    external_hrefs = [h for h in Links(report).hrefs if h and not h.startswith('#')]
    assert external_hrefs == []
    assert 'Violation page' in report and 'Review page' in report


def test_html_saved_report_preserves_https_links_and_escaping():
    url = 'https://example.invalid/a?x=1&y=2'
    report = Reporter({
        'base_url': url, 'pages_audited': 1,
        'violations': [{'page_url': url, 'page_title': '<page>'}],
        'manual_reviews': [{'page_url': url, 'page_title': '<review>'}],
    }).generate('html')
    external_hrefs = [h for h in Links(report).hrefs if h and not h.startswith('#')]
    assert external_hrefs == [url, url, url]
    assert '&lt;page&gt;' in report and '&lt;review&gt;' in report
