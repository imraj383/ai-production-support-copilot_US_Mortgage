# PostgreSQL Troubleshooting — Production Support

## Common Errors

| Error Code | Description |
|-----------|-------------|
| 23505 | Unique violation |
| 23503 | Foreign key violation |
| 28P01 | Invalid password |
| 42P01 | Undefined table |
| 53100 | Disk full |
| 53200 | Out of memory |
| 53300 | Too many connections |
| 57014 | Query cancelled (statement_timeout) |
| 55P03 | Lock not available |
| 40P01 | Deadlock detected |

## Diagnostic Steps

### Check Server Status
```bash
pg_isready -h <HOST> -p <PORT>
systemctl status postgresql
```

### Connection Count
```sql
-- Current connections vs max
SELECT COUNT(*) AS current_connections,
       (SELECT setting::int FROM pg_settings WHERE name = 'max_connections') AS max_connections
FROM pg_stat_activity;

-- Connections by state
SELECT state, COUNT(*) FROM pg_stat_activity GROUP BY state ORDER BY count DESC;

-- Connections by application
SELECT application_name, COUNT(*) FROM pg_stat_activity GROUP BY application_name ORDER BY count DESC;
```

### Blocking Queries and Locks
```sql
-- Find blocked and blocking queries
SELECT
    blocked.pid AS blocked_pid,
    blocked.usename AS blocked_user,
    blocking.pid AS blocking_pid,
    blocking.usename AS blocking_user,
    blocked.query AS blocked_query,
    blocking.query AS blocking_query,
    blocked.wait_event_type
FROM pg_stat_activity blocked
JOIN pg_locks bl ON bl.pid = blocked.pid
JOIN pg_locks kl ON kl.locktype = bl.locktype
    AND kl.database IS NOT DISTINCT FROM bl.database
    AND kl.relation IS NOT DISTINCT FROM bl.relation
    AND kl.page IS NOT DISTINCT FROM bl.page
    AND kl.tuple IS NOT DISTINCT FROM bl.tuple
    AND kl.transactionid IS NOT DISTINCT FROM bl.transactionid
    AND kl.pid != bl.pid
    AND kl.granted
JOIN pg_stat_activity blocking ON blocking.pid = kl.pid
WHERE NOT bl.granted;
```

### Cancel or Terminate a Query
```sql
-- Graceful cancel
SELECT pg_cancel_backend(<PID>);

-- Force terminate
SELECT pg_terminate_backend(<PID>);
```

### Long Running Queries
```sql
SELECT pid, usename, state, query_start,
       NOW() - query_start AS duration,
       LEFT(query, 200) AS query
FROM pg_stat_activity
WHERE state = 'active' AND query_start < NOW() - INTERVAL '5 minutes'
ORDER BY duration DESC;
```

### Table Bloat and Vacuum Status
```sql
-- Tables needing vacuum
SELECT schemaname, relname, n_dead_tup, last_vacuum, last_autovacuum
FROM pg_stat_user_tables
WHERE n_dead_tup > 10000
ORDER BY n_dead_tup DESC;

-- Run manual vacuum
VACUUM (VERBOSE, ANALYZE) <TABLE_NAME>;
```

### Disk Usage
```sql
-- Database sizes
SELECT datname, pg_size_pretty(pg_database_size(datname)) AS size
FROM pg_database ORDER BY pg_database_size(datname) DESC;

-- Top 10 largest tables
SELECT schemaname || '.' || relname AS table,
       pg_size_pretty(pg_total_relation_size(relid)) AS total_size
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_total_relation_size(relid) DESC
LIMIT 10;
```

### Replication Status
```sql
-- Check replication lag on primary
SELECT client_addr, state, sent_lsn, write_lsn, flush_lsn, replay_lsn,
       pg_wal_lsn_diff(sent_lsn, replay_lsn) AS byte_lag
FROM pg_stat_replication;
```

## Log Locations
```bash
# Default log directory
/var/log/postgresql/
/var/lib/pgsql/data/log/

# Check log config
SHOW log_directory;
SHOW log_filename;
SHOW logging_collector;
```

## Configuration Tuning
```sql
-- Key parameters to check
SELECT name, setting, unit FROM pg_settings
WHERE name IN ('shared_buffers', 'work_mem', 'maintenance_work_mem',
               'effective_cache_size', 'max_connections', 'statement_timeout',
               'idle_in_transaction_session_timeout');
```
