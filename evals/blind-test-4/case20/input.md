# Incident Summary: Website Outage on Tuesday, [date]

## Summary

On Tuesday, our website was down for about three hours, from [start time] to [end time], after a database migration failed. Customers could not use the site during that time. The site is fully back online, and no customer data was lost.

## Cause

A database migration is a planned change to how our data is structured, usually made so the website can support new features. This one failed because [brief technical reason], which left the database in a state the website could not work with. The site stayed offline until the team had the database working again.

## Next steps

1. **Post-incident review.** Confirm the full root cause, including why it took three hours to restore the site, and share the findings with this group. Owner: [name], due [date].
2. **Testing on realistic data.** Try every migration on a full-size copy of the live database first, so problems show up in testing rather than in front of customers. Owner: [name], due [date].
3. **Rollback plans.** No migration goes ahead without a tested way to undo it quickly, so a failure costs minutes rather than hours. Owner: [name], due [date].
4. **Maintenance windows.** Run migrations outside peak hours in an agreed window, and give customers advance notice when there is a risk of downtime. Owner: [name], due [date].
