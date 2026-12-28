from unittest.mock import MagicMock

import pytest
from selenium.webdriver.common.keys import Keys

from .. import shared
from ..enums import Verb
from ..models import Action, Page


@pytest.mark.parametrize("direction", ["down", "up", "left", "right"])
@pytest.mark.parametrize("spelling", ["{}", "arrow_{}", "{}_arrow"])
def test_arrow_actions_are_accepted(direction, spelling, mockbrowser):
    name = spelling.format(direction)
    page = Page("example.com")
    action = getattr(page, f"type_{name}")
    assert action.verb == "type"
    assert Verb.validate("type", "control_" + name)
    assert not Verb.validate("type", "arrow_diagonal")


@pytest.mark.parametrize("name", ["down", "arrow_down", "down_arrow"])
@pytest.mark.parametrize("modifier", [False, True])
def test_arrow_action_sends_selenium_key(name, modifier, monkeypatch):
    monkeypatch.setattr(shared, "browser", MagicMock())
    chain = MagicMock()
    monkeypatch.setattr(shared, "ActionChains", lambda driver: chain)
    chain.key_down.return_value = chain
    chain.send_keys.return_value = chain
    chain.key_up.return_value = chain
    action = Action("type", "control_" + name if modifier else name)
    monkeypatch.setattr(
        action, "_perform_action", lambda function, *args, **kw: function()
    )
    action._trying_locators()
    chain.send_keys.assert_called_once_with(Keys.DOWN)
    if modifier:
        chain.key_down.assert_called_once_with(Keys.CONTROL)
        chain.key_up.assert_called_once_with(Keys.CONTROL)
    else:
        chain.key_down.assert_not_called()
    chain.perform.assert_called_once()


@pytest.mark.parametrize("name", ["down", "arrow_down", "down_arrow"])
@pytest.mark.parametrize("modifier", [False, True])
def test_arrow_action_sends_playwright_key(name, modifier, monkeypatch):
    class MockPlaywrightBrowser:
        def __init__(self):
            self.contexts = [MagicMock()]
            self.contexts[0].pages = [MagicMock()]

    browser = MockPlaywrightBrowser()
    monkeypatch.setattr(shared, "PlaywrightBrowser", MockPlaywrightBrowser)
    monkeypatch.setattr(shared, "browser", browser)
    action = Action("type", "control_" + name if modifier else name)
    monkeypatch.setattr(
        action, "_perform_action", lambda function, *args, **kw: function()
    )
    action._trying_locators()
    key = "Control+ArrowDown" if modifier else "ArrowDown"
    browser.contexts[0].pages[0].keyboard.press.assert_called_once_with(key)
