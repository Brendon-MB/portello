import json
import re
import pytest
from app.db import SessionLocal
from app.models import PermissionGroup
from test_portal import post, reviewed_post
from test_permissions_bridge import policy_api


@pytest.mark.parametrize('mode,expected',[('inherit',None),('enabled',True),('disabled',False)])
def test_single_group_boolean_rule_preserves_three_states(client,policy_api,mode,expected):
    path=post(client,'/admin/groups',{'name':'Family'},'/admin/groups').headers['location']
    response=reviewed_post(client,path,{'version':0,'editor_format':'human','group_mode_EnableSubtitleDownloading':mode},path)
    assert response.status_code==303
    with SessionLocal() as db:
        group=db.get(PermissionGroup,int(path.rsplit('/',1)[1]));policy=json.loads(group.policy)
        if expected is None:assert 'EnableSubtitleDownloading' not in policy
        else:assert policy['EnableSubtitleDownloading'] is expected


def test_group_large_selections_are_collapsed_and_value_fields_are_opt_in(client,policy_api):
    path=post(client,'/admin/groups',{'name':'Family'},'/admin/groups').headers['location']
    html=client.get(path).text
    assert 'name="group_mode_EnableSubtitleDownloading"' in html
    assert 'name="value_EnableSubtitleDownloading"' not in html
    assert 'name="permission"' not in html
    assert re.search(r'<details class="group-policy-control group-policy-setting" data-group-policy>\s*<summary>Excluded',html)
    assert 'data-group-values disabled hidden' in html
