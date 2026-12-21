# Logging Review After 0.2.3

Included in Portello 0.2.4 Public Beta. No production settings or historical rows were changed during this review.

## Findings and Changes

| Area | Finding / Behaviour | Resolution |
| --- | --- | --- |
| Visitor IP | Audit records the ASGI client address; Uvicorn accepts forwarded IPs only from explicitly trusted proxies. Default trust is loopback. The reported 172.22.0.1 is consistent with Docker's host gateway. | Keep secure defaults. Configure the actual proxy peer in the deployment; positive and spoofed-header cases have regression coverage. |
| Generic actions | Unrecognised non-GET requests were labelled Settings updated. | Use Request with method and path; retain explicit known-action labels. No query parameters or request bodies are added. |
| Authentication | Anonymous CAPTCHA requests could look like settings changes; HTTP 200 can contain a rejected challenge. | Label challenge requested, accepted or rejected explicitly, including login/recovery purpose. Passing a challenge does not claim sign-in. Invalid login requests have their own label. |
| Verification polling | Repeated application-status/theme requests can be blocked before verification and create repeated legitimate redirects. | Identify those requests as background requests blocked pending verification; do not describe them as user settings changes or silently permit the blocked request. |
| Activity categories | Administrator sign-ins, sign-outs and personal actions were incorrectly categorised by role. | Categorise by operation and original route, with User containing everyone’s authentication/personal activity and Admin containing administrative operations. Reclassify historical views without rewriting stored records. Keep General combined and Maintenance separate. |
| Initiator / affected user | Actor and target are recorded separately; anonymous verification can legitimately affect a named account. | Retain actor/target separation. Do not label a sessionless confirmation as a signed-in user. |
| Account email | Requesting an address change could be described as updating it immediately. | Record Email confirmation requested until activation; unchanged confirmed addresses are labelled unchanged with no mail queued. |
| Admin configuration | Committed config changes are recorded; secrets show only field names/updated markers. Entity names are resolved before deletion. | Retain and verify; update editor assertions for the retired Invitation template. |
| Pages / guides / groups | Existing records include entity identity, draft/published operation and relevant changes, rather than raw content. | Retain and verify against current editor behaviour. |
| Proxied HTTP API | Native requests bypass the normal request middleware; early denials and transport failures lacked the successful response path’s dedicated metadata. | Record once in the dedicated native-proxy dispatcher, including early denials/failures, with service, actual response status, upstream status when available, actor, target and resolved client IP. No upstream payload, cookies, keys or query strings are retained. |
| SMTP | The worker's console log said delivered although only SMTP acceptance was known. | Say accepted by SMTP. Add bounded reasons when expired/invalidated or ineligible jobs are skipped. Preserve existing SMTP attempt history, safe subjects, failure codes and test context. SMTP acceptance is not proof of inbox arrival. |
| Maintenance | Advisory requests identified the notice but omitted how many jobs were queued. | Include notice title, revision and queued job count. SMTP results remain separate from queue creation. |
| Unexpected failures | An uncaught exception could bypass request audit creation. | Return a generic HTTP 500 through the normal response/audit path, including security headers and safe exception type/action metadata; never retain exception text. Cancellation still propagates. |
| Audit storage failures | A failure after an action committed could turn a successful operation into an apparent request failure and encourage duplicate retries. | Log the audit persistence failure without secrets and preserve the actual action response. Audit history cannot be guaranteed during a storage outage. |
| Runtime provider errors | An upstream exception string could enter the console log. | Record safe exception class instead. Existing integration failures retain service/user identifiers and bounded error codes. |
| Retention / access | Activity is admin-only, filtered/searchable and bounded by age/count; email attempt metadata is a distinct history. | Retain existing controls. Websocket message bodies and HTTP API payloads remain deliberately unlogged. |

## Deployment Setting for the Reported Installation

Check that 172.22.0.1 is the container's proxy peer and inspect the current value:

```powershell
docker exec portello-portello-1 printenv TRUSTED_PROXY_IPS
```

In the live deployment's `.env` file, use this value if Caddy reaches Portello through that peer:

```dotenv
TRUSTED_PROXY_IPS=127.0.0.1,172.22.0.1
```

Recreate the service from the folder containing the live compose file so its environment is reloaded. Do not use a wildcard or trust all private networks. Keep direct public access to the backend closed; requests should arrive through the trusted reverse proxy. Network recreation can change the gateway, so recheck the peer if the address changes.

Then test a new sign-in from mobile data and another from the home network. New audit entries should use their respective source addresses; users behind the same public NAT can still share an address. If they do not, inspect Caddy's forwarding configuration and any additional upstream proxies rather than trusting arbitrary headers in the application.

Historical missing IPs cannot be reconstructed from Portello's audit records. Existing gateway-valued rows also lack the original visitor address. Raw-route historical entries can benefit from corrected display labels without rewriting the recorded events.

## Verification

Checks cover trusted and untrusted forwarded IPs, anonymous and signed-in activity, challenge outcomes, failures, SMTP acceptance/failure redaction, committed config differences, named entities, queue semantics and background-worker recovery. Real visitor IP confirmation needs the deployment configuration change above; local proxy tests do not establish the live Caddy topology.

Validation result: 98 audit, SMTP, maintenance, proxy-encoding and background-recovery checks passed in the initial review run. The final authentication/IP/error/proxy/security regression run also passed, including the corrected email-confirmation expectations and CAPTCHA outcome cases. Python compilation and whitespace checks passed. No live Caddy or production-container configuration was changed.

Category follow-up: sign-in records now describe media-server/offline authentication and the persistent-session selection instead of repeating password-field placeholders. Anonymous pre-authentication requests remain anonymous; no identity is inferred from matching IPs. Original request routes are retained as safe path-only metadata for new semantic action codes, allowing admin changes to another user to remain distinct from personal account actions.
