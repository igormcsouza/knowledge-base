---
tags:

- devops
- cloudflare
- serverless
- hosting
- cost

---

# Cloudflare: Hosting a Small Site for US$0

A landing page with a contact form fits in Cloudflare's free plan, and commercial use is
allowed.

## The pieces

| Need | Service |
|---|---|
| Pages and API | Workers with static assets |
| Storage | D1 (SQLite) |
| Spam protection | Turnstile, a honeypot field, a rate-limit binding |
| Email notification | `send_email` binding |
| Analytics | Web Analytics (no cookies) |

Next.js runs on Workers through `@opennextjs/cloudflare`, including real route handlers.

## Free plan limits that matter

Checked in December 2026. Look them up again before relying on them.

- Workers: 100,000 requests a day, 10 ms of CPU per request.
- D1: 5 million rows read and 100,000 written a day, 5 GB, 10 databases. Over the daily
  limit, queries fail until midnight UTC.
- Email: free only to **verified destination addresses**. Writing to any other recipient
  needs the paid plan.
- Worker size is 64 MiB uncompressed. The old 3 MiB compressed limit was removed in
  September 2026.

## Design choices that helped

- **Fail open** on the form: the visitor's goal is to reach a person, so the WhatsApp link
  opens even if saving the lead fails.
- **Delete old personal data** with a daily cron trigger and say the retention period next
  to the consent box.
- Order the setup: create the zone, switch nameservers at the registrar, then attach
  custom domains and email. A custom domain needs an active zone.

## Several clients in one account

Isolation is limited: API tokens are scoped to the account, a zone or a user, not to one
Worker or one D1 database.

- Prefix every resource with the client's name.
- One Terraform state file, one CI token and one database per client.
- A leaked token with Workers or D1 permission reaches other clients' resources too. If
  that is not acceptable, the client needs their own account.
- There is no per-client bill; estimate usage per resource from the GraphQL Analytics API.

## Related Articles

- [CI with GitHub Actions](github-actions-ci.md)
- [AWS Lambda](aws/lambda.md)
