import pytest
from app import main


@pytest.mark.parametrize('key', ['access:discord', 'menu:42', 'access:service-local'])
def test_unmonitored_application_cards_reserve_status_space(key):
    template = main.templates.env.from_string("{% from 'blocks.html' import app_card with context %}{{ app_card('/app','Application',status_key=key,show_status=enabled,health=health) }}")
    context = dict(key=key, _=lambda value: value, font_icon_class=lambda icon: 'fa-solid fa-link')
    html = template.render(**context, enabled=True, health=None)
    assert 'class="application-health application-health-placeholder" aria-hidden="true"' in html
    assert 'data-application-health=' not in html
    assert 'application-health-placeholder' not in template.render(**context, enabled=False, health=None)
    monitored = template.render(**context, enabled=True, health='online')
    assert 'application-health-placeholder' not in monitored
    assert 'data-application-health="'+key+'"' in monitored
