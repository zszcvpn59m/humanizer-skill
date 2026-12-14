# Website outage on Tuesday, [date]

On Tuesday, our website was down for about three hours, from [start time] to [end time], after a database migration failed. Customers could not use the site during that time. The site is fully back online, and no customer data was lost.

## Cause

The migration was a planned change to how our data is structured. We usually make changes like this so the website can support new features. This one failed because [brief technical reason]. That left the database in a state the website could not work with, so the site stayed offline until the team had the database working again.

## Next steps

1. **Post-incident review.** Confirm the full root cause, including why it took three hours to restore the site, and share the findings with this group. Owner: [name], due [date].
2. **Testing on realistic data.** Run every migration on a full-size copy of the live database first, to catch problems before they reach customers. Owner: [name], due [date].
3. **Rollback plans.** No migration goes ahead without a tested way to undo it quickly, so a failure costs minutes rather than hours. Owner: [name], due [date].
4. **Maintenance windows.** Schedule migrations for an agreed window outside peak hours, and tell customers in advance when there is a risk of downtime. Owner: [name], due [date].
