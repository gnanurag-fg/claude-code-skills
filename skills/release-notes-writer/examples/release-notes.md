# Acme Cloud Monitor 3.2 release notes

*Released December 15, 2026*

This release lets you share dashboards as PDF files and send alerts to Slack, and fixes several alerting and charting issues.

## Action required

- **Agent v1 is deprecated**: The v1 monitoring agent stops receiving updates in Acme Cloud Monitor 4.0. Migrate your hosts to the v2 agent before upgrading to 4.0. [SME: confirm link to the migration guide] (ACM-1405)

## New features

### Export dashboards as PDF

You can now export any dashboard as a PDF file to share with stakeholders who don't use Acme Cloud Monitor. Open the dashboard and select **Share** > **Export as PDF**. (ACM-1412)

### Send alerts to Slack

You can now send alert notifications to a Slack channel. Add a Slack webhook under **Alerts** > **Destinations**, then select it in any alert policy. (ACM-1420)

## Enhancements

- **Dashboards**: Dashboards with 20 or more widgets now load up to twice as fast. (ACM-1433)

## Resolved issues

- Fixed an issue where an alert policy with two or more conditions sent a separate email for each matching condition instead of one email per incident. (ACM-1388)
- Fixed an issue where metric charts showed times 30 minutes off for users in half-hour time zones, such as UTC+5:30. (ACM-1395)

## Known issues

- CSV exports of reports with more than 10,000 rows are truncated. **Workaround:** Filter the report by a shorter date range and export each range separately. (ACM-1430)

---

**Excluded as internal-only (please confirm):** ACM-1401 (CI runner upgrade), ACM-1403 (alert evaluator refactor). Note: ACM-1403 mentions a ~40% latency improvement. If that's noticeable to customers, consider adding it under Enhancements. [SME: confirm]
