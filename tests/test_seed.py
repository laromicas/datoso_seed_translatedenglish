"""The 2.0 definition: golden files, and a whole run with no network."""
from pathlib import Path

from datoso.testing import check_definition, golden, run_offline

from datoso_seed_translatedenglish.seed import SEED

TESTS = Path(__file__).parent


def test_definition():
    assert check_definition(SEED) == []


def test_golden(update_golden):
    assert golden(SEED, TESTS / 'golden', update=update_golden) == []


def test_run(tmp_path):
    run = run_offline(SEED, TESTS / 'fixtures' / 'fetch', tmp_path)
    assert (run.fetched.result, run.processed.exit_code) == ('ok', 0)
    assert run.placed == [
        'Consoles/Bandai/WonderSwan Color/Translated-English/Bandai - WonderSwan Color [T-En] Collection (2022-10-06).dat',
        'Consoles/Bandai/WonderSwan/Translated-English/Bandai - WonderSwan [T-En] Collection (2025-08-27).dat',
        'Consoles/Casio/Loopy/Translated-English/Casio - Loopy [T-En] Collection (2025-04-30).dat',
    ]
