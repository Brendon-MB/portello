from pathlib import Path
from test_portal import setup,logout,login_user


def test_variable_reference_is_admin_only_and_has_no_menu_link(client):
    assert client.get('/admin/variables').status_code==401
    setup(client)
    response=client.get('/admin/variables')
    assert response.status_code==200
    assert '<code>${app_name}</code>' in response.text
    assert '<code>{app_name}</code>' in response.text
    assert '<code>{server_port}</code>' in response.text
    assert '<code>${maintenance_reason}</code>' in response.text
    assert 'Legacy title/details aliases are not supported' in response.text
    assert 'href="/admin/variables"' not in client.get('/admin').text
    assert 'href="/admin/variables"' not in client.get('/admin/users').text
    logout(client);login_user(client)
    assert client.get('/admin/variables').status_code==403


def test_reference_documents_context_and_future_names_separately():
    from app.variable_catalog import GROUPS
    sections={group['title']:dict(group['rows']) for group in GROUPS}
    assert '${series_title}' in sections['Notification variables']
    assert all('${title}' not in dict(group['rows']) for group in GROUPS)
    assert '{name}' in sections['Portal and account text']
    assert '{server_url}' in sections['Device guides']
    assert 'variable_catalog' not in Path('app/templates/admin_navigation.html').read_text()
