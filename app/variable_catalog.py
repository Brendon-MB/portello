"""Admin reference for authored content placeholders, grouped by supported context.

Update this catalogue alongside each placeholder's renderer/validator. Pending
entries document agreed 0.8.7 work and must not be presented as implemented.
"""
GROUPS = (
    {
        'title': 'Email templates',
        'note': 'Use the dollar sign and braces exactly as shown. Values depend on the email being sent.',
        'rows': (
            ('${app_name}', 'Portal name. Email templates; also supported in the browser-title setting.'),
            ('${username}', 'Recipient’s media-account username. Email templates.'),
            ('${link}', 'The action URL for that message: invitation/email confirmation, password recovery, a series item or the maintenance page. Required in invitation, address-verification and password-recovery templates.'),
            ('${minutes}', 'Email-link validity in minutes. Configured in General Email Settings. Each issued account link retains its original lifetime.'),
            ('${season}', 'Season number in a new-season notification.'),
        ),
    },
    {
        'title': 'Notification variables',
        'note': 'Use the explicit name for the notification being edited. Legacy title/details aliases are not supported.',
        'rows': (
            ('${series_title}', 'Series title in a new-season notification.'),
            ('${maintenance_title}', 'Maintenance notice Title field.'),
            ('${maintenance_reason}', 'Maintenance notice Reason / Description field.'),
        ),
    },
    {
        'title': 'Newsletter previews',
        'note': 'Supported in newsletter subjects, headings, labels and text blocks. Viewing data comes from configured data blocks, rather than text variables.',
        'rows': (
            ('${app_name}', 'Configured portal name.'),
            ('${username}', 'Selected preview recipient’s username, or Alex for a sample recipient.'),
        ),
    },
    {
        'title': 'Portal and account text',
        'note': 'These use braces without a dollar sign and are available only in the contexts listed.',
        'rows': (
            ('{username}', 'Signed-in username in page-builder block titles, bodies and image descriptions; also available in device-guide text. Blank for signed-out page visitors.'),
            ('{page_title}', 'Current page title inside a Title block’s title.'),
            ('{app_name}', 'Portal name in footer text, footer columns and supported footer-builder text fields.'),
            ('{name}', 'Signed-in username in the account greeting title.'),
        ),
    },
    {
        'title': 'Device guides',
        'note': 'These use the application’s configured public connection address, not its private API address.',
        'rows': (
            ('{server_url}', 'Full public application/server address, including scheme and any configured port.'),
            ('{server_host}', 'Hostname from that public address, without its scheme or port.'),
            ('{server_port}', 'Port from that public address; defaults to 443 for HTTPS or 80 for HTTP. Blank when no address is configured.'),
            ('{username}', 'Signed-in user’s media-account username in guide titles, summaries and step text.'),
        ),
    },
)
