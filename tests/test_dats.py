"""A DAT without [T-En] in the Retroplay item is named by EnhancedDat and recorded under the enhanced seed."""
import importlib.util

import pytest
from datoso.repositories.dat_file import DatFile
from datoso_seed_translatedenglish.dats import TranslatedEnglishDat

DAT = '<?xml version="1.0"?>\n<datafile>\n<header><name>{name}</name><description>{name}</description></header>\n</datafile>\n'


@pytest.fixture(autouse=True)
def no_systems_lookup(monkeypatch):
    """The systems table is not needed here (and would open the user's database)."""
    monkeypatch.setattr(DatFile, 'overrides', lambda self: None)


def dat_file(tmp_path, name, date):
    path = tmp_path / f'{name} ({date}).dat'
    path.write_text(DAT.format(name=name), encoding='utf-8')
    return path


def test_enhanced_dat_is_recorded_as_enhanced(tmp_path):
    pytest.importorskip('datoso_seed_enhanced')  # an optional fallback, not a dependency
    path = dat_file(tmp_path, 'Sega - Mega Drive - Enhanced Colors', '2026-05-06')
    dat = TranslatedEnglishDat(file=path, seed='translatedenglish')  # the processor passes the running seed
    data = dat.dict()
    assert data['seed'] == 'enhanced'
    assert (data['company'], data['system'], data['date']) == ('Sega', 'Mega Drive', '2026-05-06')


def test_without_enhanced_an_unparsable_name_is_an_error(tmp_path, monkeypatch):
    real = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, 'find_spec', lambda name: None if name == 'datoso_seed_enhanced' else real(name))
    path = dat_file(tmp_path, 'Sega - Mega Drive - Enhanced Colors', '2026-05-06')
    with pytest.raises(ValueError, match='Could not parse Sega - Mega Drive - Enhanced Colors'):
        TranslatedEnglishDat(file=path, seed='translatedenglish').dict()


def test_translated_dat_stays_translatedenglish(tmp_path):
    path = dat_file(tmp_path, 'Nintendo - Virtual Boy [T-En] Collection', '2023-07-21')
    data = TranslatedEnglishDat(file=path, seed='translatedenglish').dict()
    assert data['seed'] == 'translatedenglish'
    assert (data['company'], data['system'], data['path'].endswith('Translated-English')) == \
        ('Nintendo', 'Virtual Boy', True)


def test_import_rule_uses_the_seed_name():
    from datoso_seed_translatedenglish.rules import get_rules  # noqa: PLC0415
    assert {rule['seed'] for rule in get_rules()} == {'translatedenglish'} == {TranslatedEnglishDat.seed}
