from pathlib import Path
from test_portal import setup,logout,login_user


def test_variable_reference_is_admin_only_and_has_no_menu_link(client):
    assert client.get('/admin/variables').status_code==401
    setup(client)
    response=client.get('/admin/variables')
    assert response.status_code==200
    assert '<code>{app_name}</code>' in response.text
    assert '<code>${' not in response.text
    assert 'Use {variable_name} everywhere.' in response.text
    assert '<code>{server_port}</code>' in response.text
    assert '<code>{maintenance_reason}</code>' in response.text
    assert 'Legacy title/details aliases are not supported' in response.text
    for heading in ('Email Templates','Maintenance Notifications','Newsletter Templates','Portal and Account Text','Device Guides'):
        assert '<h2>'+heading+'</h2>' in response.text
    assert 'href="/admin/variables"' not in client.get('/admin').text
    assert 'href="/admin/variables"' not in client.get('/admin/users').text
    logout(client);login_user(client)
    assert client.get('/admin/variables').status_code==403


def test_reference_groups_newsletter_and_maintenance_variables_by_context():
    from app.variable_catalog import GROUPS
    sections={group['title']:dict(group['rows']) for group in GROUPS}
    assert '{series_title}' in sections['Newsletter Templates']
    assert '{season}' in sections['Newsletter Templates']
    assert '{series_title}' not in sections['Maintenance Notifications']
    assert '{season}' not in sections['Maintenance Notifications']
    assert '{season}' not in sections['Email Templates']
    assert '{maintenance_title}' in sections['Maintenance Notifications']
    assert '{maintenance_reason}' in sections['Maintenance Notifications']
    assert all('{title}' not in dict(group['rows']) for group in GROUPS)
    assert '{name}' in sections['Portal and Account Text']
    assert '{server_url}' in sections['Device Guides']
    assert 'variable_catalog' not in Path('app/templates/admin_navigation.html').read_text()
