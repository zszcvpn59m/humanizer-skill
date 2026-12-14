# Incident summary: website outage on Tuesday, [date]

On Tuesday, our website was down for about three hours, from [start time] to [end time], after a database migration failed. Customers could not use the site during that time. The site is fully back online, and no customer data was lost.

## Cause

A database migration is a planned change to how our data is structured, usually made so the website can support new features. This one failed because [brief technical reason]. That left the database in a state the website could not work with, and the site stayed offline until the team got the database working again.

## Next steps

1. Run a post-incident review to confirm the full root cause, including why it took three hours to restore the site, and share the findings with this group. Owner: [name], due [date].
2. Test every migration on a full-size copy of the live database first, so we catch problems in testing before customers see them. Owner: [name], due [date].
3. No migration goes ahead without a tested way to undo it quickly. If one fails, we should be back to normal in minutes rather than hours. Owner: [name], due [date].
4. Schedule migrations for an agreed maintenance window outside peak hours, and give customers advance notice when there is a risk of downtime. Owner: [name], due [date].
