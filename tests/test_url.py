"""Test URLs."""

import re

import pytest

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


@assert_no_logs
def test_base_url_in_var():
    # Regression test for #2789.
    FakeHTML(
        string='<p style="--b: url(pattern.png); background-image: var(--b)">',
        base_url=BASE_URL).write_pdf()


def test_data_url_not_logged_in_full():
    # Regression test for #3079: the payload of a data: URL must not be
    # written to the logs when the image fails to load.
    payload = 'A' * 10000
    with capture_logs() as logs:
        FakeHTML(
            string=f'<img src="data:image/png;base64,{payload}">').write_pdf()

    assert len(logs) == 1
    assert 'Failed to load image' in logs[0]
    assert 'data:image/png;base64,…' in logs[0]
    assert payload not in logs[0]
