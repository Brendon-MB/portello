import pytest
from scripts.check_interface_title_case import title_case,source_keys
from app import i18n


@pytest.mark.parametrize('source,expected',[
 ('Create A Page','Create a Page'),('A Created Page','A Created Page'),
 ('Add A Block','Add a Block'),('Add A Choice','Add a Choice'),
 ('Email Templates And SMTP Settings','Email Templates and SMTP Settings'),
 ('View Portal As {name}','View Portal as {name}'),
 ('Step {number} Of 6','Step {number} of 6'),
 ('Sign In To Seerr','Sign In to Seerr'),
 ('Guide · In Progress','Guide · In Progress'),
 ('View Release On GitHub','View Release on GitHub'),
 ('Choose ${app_name} For API Access','Choose ${app_name} for API Access'),
])
def test_conventional_interface_title_case(source,expected):
    assert title_case(source)==expected


def test_english_heading_and_button_labels_follow_conventional_title_case():
    catalog=i18n.CATALOGS['en']
    assert all(title_case(catalog[key])==catalog[key] for key in source_keys(catalog))
