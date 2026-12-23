"""The 2.0 definition of the seed (datoso 2 uses it from phase 8 of the overhaul; until then the 1.x modules)."""
from importlib.util import find_spec

from datoso.seed import (
    DatInfo,
    FetchContext,
    NameContext,
    NameParts,
    SeedDefinition,
    SeedProcessError,
    Source,
    last_group,
    split_name,
)
from datoso_fetch_internetarchive import fetch_item

from datoso_seed_translatedenglish import __description__, __version__

MARK = '[T-En]'


def name(dat: DatInfo, ctx: NameContext) -> NameParts:
    """Name a DAT: ``<company> - <system> [T-En] …``; one without the mark belongs to the seed enhanced."""
    title, mark, _ = (dat.name or '').partition(MARK)
    parts = split_name(title)
    if not mark and find_spec('datoso_seed_enhanced'):
        from datoso_seed_enhanced.seed import name as name_enhanced  # noqa: PLC0415 - an optional seed
        return _owned_by_enhanced(name_enhanced(dat, ctx))
    if not mark or len(parts) < 2:  # noqa: PLR2004
        msg = f'Could not parse {dat.name}. Expected format: <company> - <system> {MARK}'
        raise SeedProcessError(msg)
    return NameParts(company=parts[0], system=' - '.join(parts[1:]), collection='Translated-English',
                     date=last_group(dat.file.name))


def _owned_by_enhanced(parts: NameParts) -> NameParts:
    return NameParts(**{**vars(parts), 'seed': 'enhanced'})


def fetch(ctx: FetchContext) -> None:
    """Download the packs of the archive.org item."""
    fetch_item(ctx, 'Retroplay-En-ROMs-2025', 'DATs')


SEED = SeedDefinition(
    name='translatedenglish', prefix='t_en', description=__description__, version=__version__,
    fetch=fetch,
    sources=(Source(folder='', namer=name),),
    rules=({'name': 'Translated English', 'key': 'name', 'operator': 'contains', 'value': MARK},),
    folder='t_en',
)
