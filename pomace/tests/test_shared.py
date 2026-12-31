# pylint: disable=unused-variable,unused-argument

from unittest.mock import Mock

import pytest

from .. import shared
from ..compat import PlaywrightBrowser


def describe_type_key_with_modifier():
    def it_presses_multiple_modifiers_in_playwright(monkeypatch):
        page = Mock()
        browser = Mock(spec=PlaywrightBrowser, contexts=[Mock(pages=[page])])
        monkeypatch.setattr(shared, "browser", browser)

        press = shared.client.type_key_with_modifier(["control", "shift", "enter"])
        page.keyboard.press.assert_not_called()

        press()
        page.keyboard.press.assert_called_once_with("Control+Shift+Enter")

    def it_rejects_multiple_modifiers_in_splinter(mockbrowser):
        with pytest.raises(ValueError, match="Multiple modifier keys"):
            shared.client.type_key_with_modifier(["control", "shift", "enter"])
