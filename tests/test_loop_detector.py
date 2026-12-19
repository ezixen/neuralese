"""Tests for loop_detector."""

from __future__ import annotations

import os
import tempfile

import pytest

import scripts.testing.loop_detector as ld


@pytest.fixture
def fresh_db(monkeypatch):
    """Provide a fresh loop_detector DB with a temp path."""
    path = tempfile.mktemp(suffix=".db")
    monkeypatch.setattr(ld, "DB_PATH", path)
    ld.init_db()
    yield path
    try:
        os.remove(path)
    except OSError:
        pass


def test_init_db(fresh_db):
    ld.init_db()  # idempotent


def test_log_step_and_get_next(fresh_db):
    step_id = ld.log_step("test_step", "completed", "details")
    assert step_id == 1
    next_step = ld.get_next_step_number(ld.get_db())
    assert next_step == 2


def test_log_loop_check(fresh_db):
    check_id = ld.log_loop_check(5, True, "loop found", "break loop")
    assert check_id == 1


def test_check_for_loops(fresh_db):
    detected, details = ld.check_for_loops()
    assert isinstance(detected, bool)
    assert isinstance(details, str)
