# PostgreSQL connector validation

Verified end-to-end on 2026-11-27 using Windows Power BI Desktop 2.160.1151.0, PostgreSQL 18.6 in WSL (Docker Compose), and the Npgsql 4.0.17.0 provider included in Power BI Desktop.

## Evidence

- PostgreSQL container health check passed.
- Windows loopback connection to port 55432 and PostgreSQL protocol handshake passed.
- The installed Npgsql driver authenticated and returned the expected query totals.
- Power Query's Production preview showed 540 rows and nine fields (eight source fields and a derived month field).
- PostgreSQL activity showed actual connections from Mashup Engine executing the read-only SELECT from public.production.
- After approving the native query, a fresh isolated PBIP with the exact expression in power-query/postgresql.m successfully refreshed its import model.
- The report displayed the expected totals and responded to the Line C slicer. Clearing the slicer restored the full dataset totals.

| Check | Full report | Line C |
|---|---:|---:|
| Total output | 507,571 | 179,237 |
| Defective units | 12,594 | 6,310 |
| Yield | 97.52% | 96.48% |
| Total cost (CNY, report rounded) | 2,692,141 | 945,912 |

The database total cost before display rounding was CNY 2,692,141.45. The overall report's cost per unit was CNY 5.30.

## Reproduce in Power BI Desktop

1. Start the local database with docker compose up -d --wait.
2. Open ManufacturingBI.pbip, then Transform data > Production > Advanced Editor. Replace the embedded source with power-query/postgresql.m. Alternatively, in a fresh copy of the PBIP project, replace the Production partition's M expression in ManufacturingBI.SemanticModel/model.bim with the same expression before opening Power BI.
3. If prompted, use database authentication with the local demo credentials in compose.yaml. The server is localhost:55432 and the database is manufacturing. SSL is disabled for this local demonstration only.
4. Review and approve the specific read-only native query (Edit Permissions) if prompted. Keep the global native query security setting enabled.
5. Select Close & Apply, then refresh. Check the KPIs above, select Line C, and clear the selection.

Troubleshooting: a refresh initiated before source authorization may remain in a calculating state. After authorizing the query, cancel the stale refresh or reopen a clean copy and refresh again. In the actual validation, the initial copy had a stale loading state; the fresh copy completed successfully.

The default repository project remains self-contained and uses embedded data, while the optional PostgreSQL import source is now verified end-to-end. This is import mode, not DirectQuery or real-time streaming.
