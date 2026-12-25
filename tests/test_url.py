"""Test URLs."""

import re

import pytest

from weasyprint.urls import shorten_url

from .testing_utils import BASE_URL, FakeHTML, assert_no_logs, capture_logs


@pytest.mark.parametrize(('url', 'base_url'), [
    ('https://weasyprint.org]', BASE_URL),
    ('https://weasyprint.org]', 'https://weasyprint.org]'),
    ('https://weasyprint.org/', 'https://weasyprint.org]'),
])
def test_malformed_url_link(url, base_url):
    """Test malformed URLs."""
    with capture_logs() as logs:
        pdf = FakeHTML(
            string=f'<p><a href="{url}">My Link</a></p>',
            base_url=base_url).write_pdf()

    assert len(logs) == 1
    assert 'Malformed' in logs[0]
    assert ']' in logs[0]

    uris = re.findall(b'/URI \\((.*)\\)', pdf)
    types = re.findall(b'/S (/\\w*)', pdf)
    subtypes = re.findall(b'/Subtype (/\\w*)', pdf)

    assert uris.pop(0) == url.encode()
    assert subtypes.pop(0) == b'/Link'
    assert types.pop(0) == b'/URI'


def test_shorten_url():
    assert shorten_url('https://weasyprint.org/') == 'https://weasyprint.org/'
    assert shorten_url(None) is None
    url = 'data:image/png;base64,' + 'A' * 1000
    assert shorten_url(url) == f'data:image/png;base64,… ({len(url)} characters)'
    assert shorten_url('data:,hello') == 'data:,… (11 characters)'
    assert shorten_url('data:hello') == 'data:,… (10 characters)'


def test_failed_data_image_log_is_shortened():
    # The whole data URL must not end up in the log.
    data = 'A' * 1000
    with capture_logs() as logs:
        FakeHTML(
            string=f'<img src="data:image/png;base64,{data}">').write_pdf()

    assert len(logs) == 1
    assert logs[0].startswith(
        "ERROR: Failed to load image at 'data:image/png;base64,…")
    assert data not in logs[0]


@assert_no_logs
def test_base_url_in_var():
    # Regression test for #2789.
    FakeHTML(
        string='<p style="--b: url(pattern.png); background-image: var(--b)">',
        base_url=BASE_URL).write_pdf()
