import re
import pytest
from sqlalchemy import select
from app.db import SessionLocal
from app.models import User
from test_portal import setup


def table(client):
    response=client.get('/admin/users')
    assert response.status_code==200
    return re.search(r'<table\b.*?</table>',response.text,re.S)[0]


def test_users_list_has_separate_email_and_verified_columns_without_invitation_controls(client):
    setup(client)
    html=table(client)
    heads=re.findall(r'<th\b[^>]*>(.*?)</th>',html,re.S)
    assert heads==['USER','ROLE','STATUS','EMAIL','VERIFIED','API SYNCH']
    assert '<form' not in html and '<input' not in html
    assert 'Send Invitation' not in html and 'Send Confirmation' not in html
    assert 'action="/admin/user-email"' not in html
    assert re.search(r'href="/admin/users/\d+"',html)


@pytest.mark.parametrize('email,verified,colour,label',[
    (None,False,'red','Email not confirmed'),
    (None,True,'red','Email not confirmed'),
    ('recorded@example.com',False,'red','Email not confirmed'),
    ('recorded@example.com',True,'green','Email confirmed'),
])
def test_email_badge_matches_edit_user_for_each_saved_state(client,email,verified,colour,label):
    setup(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email=email;user.email_verified=verified;db.commit()
    html=table(client)
    row=next(row for row in re.findall(r'<tr\b.*?</tr>',html,re.S) if 'href="/admin/users/'+str(uid)+'"' in row)
    def has_badge(fragment):
        required={'sync-indicator','email-verification-badge','sync-'+colour}
        return any(required <= set(classes.split()) and text==label for classes,text in re.findall(r'<span class="([^"]+)">([^<]*)</span>',fragment))
    assert has_badge(row)
    assert '● '+label not in row
    assert 'data-label="Verified"' in row
    assert has_badge(client.get('/admin/users/'+str(uid)).text)
    assert ('recorded@example.com' if email else '—') in row
