# Copyright (C) 2026 Mavinum
# SPDX-License-Identifier: GPL-3.0-only

from __future__ import annotations

import pytest

from coffeebot.db.users import CreateUser, User
from coffeebot.gui.widgets.user_management import AddUserWidget, EditUserWidget

pytestmark = pytest.mark.usefixtures("qapp")


class _DummyUserDB:
    """Capture updates made by the user editor."""

    def __init__(self) -> None:
        self.updated_user: User | None = None

    def update(self, user: User) -> None:
        """Record the updated user."""
        self.updated_user = user


class _DummyAddUserDB:
    """Capture users created by the add-user form."""

    def __init__(self) -> None:
        self.added_user: CreateUser | None = None

    def add(self, user: CreateUser) -> None:
        """Record the new user."""
        self.added_user = user


def test_add_user_treats_blank_balance_as_zero() -> None:
    """Blank balance input is saved as zero and the reset keeps a valid default."""
    database = _DummyAddUserDB()
    widget = AddUserWidget(db=database)  # ty: ignore[invalid-argument-type]
    widget.forename_label.setText("First")
    widget.surename_label.setText("Last")
    widget.email_label.setText("test@example.com")
    widget.consent_check.setChecked(True)
    widget.balance_label.clear()

    widget.add_user_button.click()

    assert database.added_user is not None
    assert database.added_user.balance == 0.0
    assert widget.balance_label.text() == "0.00"


def test_add_user_rejects_invalid_email() -> None:
    """Require the email field to pass its validator before saving."""
    database = _DummyAddUserDB()
    widget = AddUserWidget(db=database)  # ty: ignore[invalid-argument-type]
    widget.forename_label.setText("First")
    widget.surename_label.setText("Last")
    widget.email_label.setText("not-an-email")
    widget.consent_check.setChecked(True)

    widget.add_user_button.click()

    assert database.added_user is None
    assert "182, 82, 93" in widget.email_label.styleSheet()


@pytest.mark.parametrize(("telegram_id", "expected"), [("", None), ("  ", None), ("12345", 12345)])
def test_save_user_accepts_optional_telegram_id(telegram_id: str, expected: int | None) -> None:
    """Save an empty Telegram ID as None and preserve numeric IDs."""
    database = _DummyUserDB()
    widget = EditUserWidget(db=database)  # ty: ignore[invalid-argument-type]
    user = User(1, "First", "Last", "Group", "test@example.com", None, 10.0)
    widget.set_user(user)
    assert widget.telegram_label.text() == ""
    widget.telegram_label.setText(telegram_id)

    widget.save_button.click()

    assert database.updated_user is user
    assert user.telegram_id == expected


@pytest.mark.parametrize(("telegram_id", "expected"), [("", None), ("  ", None), ("12345", 12345)])
def test_delete_user_accepts_optional_telegram_id(telegram_id: str, expected: int | None) -> None:
    """Delete with an empty Telegram ID without attempting int("")."""
    widget = EditUserWidget()
    user = User(1, "First", "Last", "Group", "test@example.com", None, 10.0)
    widget.set_user(user)
    widget.telegram_label.setText(telegram_id)

    widget.delete_button.click()

    assert user.telegram_id == expected
