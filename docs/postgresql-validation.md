# PostgreSQL connector validation

Verified 2026-11-27 on Windows Power BI Desktop 2.160.1151.0, with PostgreSQL 18.6 running in WSL via Docker Compose.

## Evidence

- PostgreSQL container health check passed.
- Windows loopback connection to port 55432 succeeded. The server returned a valid PostgreSQL SSL negotiation response (SSL is disabled for this localhost-only demo).
- The Npgsql 4.0.17.0 assembly included in Power BI Desktop authenticated to the database and executed a read-only SQL query on Windows.
- Query results: 540 records, 507,571 units, 12,594 defective units, CNY 2,692,141.45 total cost. These match the expected KPIs and the embedded-data report.
- A separate PBIP validation copy using the PostgreSQL M expression opened in Power BI; Power Query showed the expected native SQL permission prompt. The import refresh has not yet completed. No global Power BI security setting was changed.

## Finish in Power BI

1. In the PostgreSQL-source report, open Transform data (Power Query), select Production, and click Edit Permissions on the native query warning.
2. Check the displayed SQL: it selects the eight source columns from public.production. Authorize this known read-only query only.
3. If prompted for credentials, use database authentication with the local demo account defined in compose.yaml. The server is localhost:55432; database is manufacturing. The optional unencrypted connection is intended only for this loopback demonstration.
4. Choose Close & Apply, then refresh. Check the total output (507,571), defects (12,594), yield (97.52%) and total cost (CNY 2,692,141.45). Filter Line C and confirm 179,237 output and 96.48% yield, then clear the filter.

The default repository project remains self-contained and uses embedded data.
