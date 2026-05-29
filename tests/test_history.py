import json
import pytest
from pathlib import Path
from unittest.mock import patch

import calc.history as history_module
from calc.history import add_entry, clear_history, load_history, save_history


@pytest.fixture(autouse=True)
def temp_history(tmp_path, monkeypatch):
    fake_file = tmp_path / ".calc_history"
    monkeypatch.setattr(history_module, "HISTORY_FILE", fake_file)
    yield fake_file


class TestLoadHistory:
    def test_returns_empty_list_when_no_file(self):
        assert load_history() == []

    def test_returns_saved_entries(self, temp_history):
        data = [{"expression": "1+1", "result": 2}]
        temp_history.write_text(json.dumps(data))
        assert load_history() == data

    def test_returns_empty_list_on_corrupt_json(self, temp_history):
        temp_history.write_text("not valid json{{{")
        assert load_history() == []

    def test_returns_empty_list_when_json_is_not_list(self, temp_history):
        temp_history.write_text('{"key": "value"}')
        assert load_history() == []


class TestSaveHistory:
    def test_saves_entries_as_json(self, temp_history):
        data = [{"expression": "2*3", "result": 6}]
        save_history(data)
        assert json.loads(temp_history.read_text()) == data

    def test_overwrites_existing_file(self, temp_history):
        save_history([{"expression": "1+1", "result": 2}])
        save_history([{"expression": "3+3", "result": 6}])
        loaded = json.loads(temp_history.read_text())
        assert len(loaded) == 1
        assert loaded[0]["expression"] == "3+3"


class TestAddEntry:
    def test_adds_entry_to_empty_history(self, temp_history):
        add_entry("1+1", 2)
        history = load_history()
        assert len(history) == 1
        assert history[0] == {"expression": "1+1", "result": 2}

    def test_appends_to_existing_history(self, temp_history):
        add_entry("1+1", 2)
        add_entry("3*3", 9)
        history = load_history()
        assert len(history) == 2
        assert history[1]["expression"] == "3*3"

    def test_trims_to_max_10_entries(self, temp_history):
        for i in range(15):
            add_entry(f"{i}+0", i)
        history = load_history()
        assert len(history) == 10
        assert history[0]["result"] == 5
        assert history[-1]["result"] == 14

    def test_stores_float_result(self, temp_history):
        add_entry("1/3", 1 / 3)
        history = load_history()
        assert history[0]["result"] == pytest.approx(1 / 3)


class TestClearHistory:
    def test_deletes_history_file(self, temp_history):
        temp_history.write_text("[]")
        clear_history()
        assert not temp_history.exists()

    def test_no_error_when_no_file(self):
        clear_history()  # should not raise
