"""CLI flags of the translatedenglish seed: the Internet Archive plugin's options."""

from unittest import mock

import pytest
from datoso.commands import cli
from datoso.configuration import config
from datoso_seed_translatedenglish.args import init_config
from typer.testing import CliRunner

runner = CliRunner()


@pytest.fixture(autouse=True)
def ia_config(monkeypatch):
    """Fresh INTERNET_ARCHIVE section; the seed command itself is not run."""
    monkeypatch.setattr(cli, 'command_seed', mock.Mock())
    monkeypatch.setattr(cli, 'initial_setup', mock.Mock())
    saved = dict(config['INTERNET_ARCHIVE']) if config.has_section('INTERNET_ARCHIVE') else None
    config.remove_section('INTERNET_ARCHIVE')
    init_config()
    yield
    config.remove_section('INTERNET_ARCHIVE')
    if saved is not None:
        config['INTERNET_ARCHIVE'] = saved


def test_help_lists_the_ia_option():
    result = runner.invoke(cli.app, ['translatedenglish', '-h'])
    assert result.exit_code == 0, result.output
    assert '--use-ia' in result.output
    assert '--use-internal' in result.output


@pytest.mark.parametrize(('argv', 'expected'), [([], 'True'), (['--use-internal'], 'False'), (['--use-ia'], 'True')])
def test_flag_sets_the_downloader(argv, expected):
    result = runner.invoke(cli.app, ['translatedenglish', '-p', *argv])
    assert result.exit_code == 0, result.output
    assert config.get('INTERNET_ARCHIVE', 'IADownloadUtility') == expected
