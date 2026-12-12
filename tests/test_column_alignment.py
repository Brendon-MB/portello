from copy import deepcopy
import pytest
from app import portal
from app.db import SessionLocal
from app.visual_builder import load, version
from test_portal import setup
from test_visual_studio import design


@pytest.mark.parametrize('horizontal', ['left', 'center', 'right'])
@pytest.mark.parametrize('vertical,css_value', [('top','start'),('middle','center'),('bottom','end')])
def test_column_alignment_roundtrip_and_rendering(client, horizontal, vertical, css_value):
    setup(client)
    with SessionLocal() as db:
        layout = load(db, 'home', True)
        revision = version(db, 'home')
    layout['blocks'].extend([
        dict(id='aligned-column',kind='columns',region='main',span=6,order=900,columns=1,
             style={'align':horizontal},vertical_align=vertical),
        dict(id='column-logo',kind='image',region='main',span=12,order=910,parent='aligned-column',slot=0,
             url='/static/services/emby.png',alt='Logo',image_width=180,image_unit='px'),
        dict(id='neighbor',kind='text',region='main',span=6,order=920,title='Neighbor',body='Taller neighboring content'),
    ])
    preview = design(client, 'home', 'preview', layout, revision)
    assert preview.status_code == 200, preview.text
    assert 'data-column-alignment="' + vertical + '"' in preview.text
    assert '--column-content-align:' + css_value + ';' in preview.text
    assert 'text-align:' + horizontal + ';' in preview.text
    saved = design(client, 'home', 'save', layout, revision)
    assert saved.status_code == 200, saved.text
    with SessionLocal() as db:
        draft = load(db, 'home', True)
        draft_revision = version(db, 'home')
    column = next(block for block in draft['blocks'] if block['id'] == 'aligned-column')
    assert column['style']['align'] == horizontal
    assert column['vertical_align'] == vertical
    assert design(client, 'home', 'publish', draft, draft_revision).status_code == 200
    html = client.get('/home').text
    assert 'data-column-alignment="' + vertical + '"' in html
    assert '--column-content-align:' + css_value + ';' in html


@pytest.mark.parametrize('value', ['left', 'stretch', None, True, 'center;display:none'])
def test_invalid_vertical_alignment_is_rejected(value):
    layout = deepcopy(portal.DEFAULT)
    layout['blocks'].append(dict(id='bad-column',kind='columns',region='main',span=12,order=999,
                                 columns=1,vertical_align=value))
    with pytest.raises(ValueError, match='Invalid vertical alignment'):
        portal.validate(layout)


def test_legacy_columns_keep_existing_settings():
    layout = deepcopy(portal.DEFAULT)
    column = dict(id='legacy',kind='columns',region='main',span=12,order=999,columns=1,style={'align':'right'})
    layout['blocks'].append(column)
    portal.validate(layout)
    assert 'vertical_align' not in column
    assert column['style']['align'] == 'right'


def test_header_column_widths_and_vertical_alignment_render_together(client):
    setup(client)
    with SessionLocal() as db:
        layout = load(db, 'header', True)
    column = next(block for block in layout['blocks'] if block['kind'] == 'columns')
    column['vertical_align'] = 'bottom'
    expected = 'grid-template-columns:' + 'fr '.join(str(size) for size in column['column_sizes']) + 'fr;--column-content-align:end;'
    preview = design(client, 'header', 'preview', layout)
    assert preview.status_code == 200, preview.text
    assert expected in preview.text
