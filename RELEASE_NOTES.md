# Gatearr 0.6.1

## Improvements

- Verify the last successfully used Emby or Jellyfin password locally during connection failures or upstream server errors.
- Keep valid portal sessions, portal settings, and locally authorized service proxies available during media-server outages.
- Show connection-problem notices for the configured services visible to each user, refreshed every minute.

## Upgrade

Back up the complete /data volume and retain the existing secret key. No database migration is required.
After upgrading, each user must complete one successful online login before offline login is available.
Passwords are stored as Argon2 hashes. Explicit authentication rejection never triggers offline login.
External password changes refresh the local hash on the next successful online login. Account revocation
is enforced when detected by the existing media-server synchronization or online account checks.
The Docker personal tag continues to identify the newest personal release.
