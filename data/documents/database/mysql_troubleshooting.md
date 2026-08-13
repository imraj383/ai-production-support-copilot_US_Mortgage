# MySQL Troubleshooting — Production Support

## Common Errors

| Error Code | Description |
|-----------|-------------|
| 1040 | Too many connections |
| 1045 | Access denied for user |
| 1062 | Duplicate entry for key |
| 1205 | Lock wait timeout exceeded |
| 1213 | Deadlock found when trying to get lock |
| 1146 | Table doesn't exist |
| 2002 | Can't connect to local MySQL server through socket |
| 2003 | Can't connect to MySQL server on host |
| 2006 | MySQL server has gone away |
| 1114 | Table is full |

## Diagnostic Steps

### Check Server Status
```bash
systemctl status mysql
mysqladmin -u root -p status
mysqladmin -u root -p processlist
```

### Connection Issues

```bash
# Check if MySQL is listening
ss -tlnp | grep 3306

# Test connection
mysql -h <HOST> -P <PORT> -u <USER> -p -e "SELECT 1"

# Check max connections vs current
mysql -e "SHOW VARIABLES LIKE 'max_connections';"
mysql -e "SHOW STATUS LIKE 'Threads_connected';"
```

### Too Many Connections (Error 1040)
```sql
-- Check current connections
SHOW STATUS LIKE 'Threads_connected';
SHOW PROCESSLIST;

-- Increase max connections (runtime)
SET GLOBAL max_connections = 500;

-- Kill idle connections
SELECT CONCAT('KILL ', id, ';') FROM information_schema.processlist
WHERE command = 'Sleep' AND time > 300;
```

### Lock Wait Timeout (Error 1205)
```sql
-- Show InnoDB lock waits
SELECT r.trx_id AS waiting_trx, r.trx_mysql_thread_id AS waiting_thread,
       b.trx_id AS blocking_trx, b.trx_mysql_thread_id AS blocking_thread,
       r.trx_query AS waiting_query
FROM information_schema.innodb_lock_waits w
JOIN information_schema.innodb_trx b ON b.trx_id = w.blocking_trx_id
JOIN information_schema.innodb_trx r ON r.trx_id = w.requesting_trx_id;

-- For MySQL 8.0+
SELECT * FROM performance_schema.data_lock_waits;
```

### Deadlocks (Error 1213)
```sql
-- Show latest deadlock info
SHOW ENGINE INNODB STATUS\G

-- Check innodb_print_all_deadlocks for logging
SHOW VARIABLES LIKE 'innodb_print_all_deadlocks';
SET GLOBAL innodb_print_all_deadlocks = ON;
```

### Slow Queries
```sql
-- Enable slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;
SHOW VARIABLES LIKE 'slow_query_log_file';

-- Find currently running long queries
SELECT id, user, host, db, command, time, state, LEFT(info, 200) AS query
FROM information_schema.processlist
WHERE command != 'Sleep' AND time > 10
ORDER BY time DESC;
```

### Table and Disk Usage
```sql
-- Top tables by size
SELECT table_schema AS db, table_name,
       ROUND(data_length / 1024 / 1024, 2) AS data_mb,
       ROUND(index_length / 1024 / 1024, 2) AS index_mb,
       ROUND((data_length + index_length) / 1024 / 1024, 2) AS total_mb
FROM information_schema.tables
ORDER BY (data_length + index_length) DESC
LIMIT 20;

-- Database sizes
SELECT table_schema AS db,
       ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS size_mb
FROM information_schema.tables
GROUP BY table_schema
ORDER BY size_mb DESC;
```

### Replication Status
```sql
-- On replica
SHOW REPLICA STATUS\G

-- Key fields to check:
-- Replica_IO_Running: Yes
-- Replica_SQL_Running: Yes
-- Seconds_Behind_Source: 0
-- Last_Error: (should be empty)
```

## MySQL Server Gone Away (Error 2006)
Common causes:
- `wait_timeout` or `interactive_timeout` too low
- `max_allowed_packet` too small for large queries
- Server crashed or restarted

```sql
SHOW VARIABLES LIKE 'wait_timeout';
SHOW VARIABLES LIKE 'max_allowed_packet';

-- Increase if needed
SET GLOBAL wait_timeout = 28800;
SET GLOBAL max_allowed_packet = 67108864;
```

## Log Locations
```bash
# Error log
SHOW VARIABLES LIKE 'log_error';

# General query log
SHOW VARIABLES LIKE 'general_log_file';

# Slow query log
SHOW VARIABLES LIKE 'slow_query_log_file';

# Binary logs
SHOW BINARY LOGS;
```

## Key Configuration Parameters
```sql
SELECT @@innodb_buffer_pool_size / 1024 / 1024 AS buffer_pool_mb,
       @@max_connections,
       @@wait_timeout,
       @@innodb_lock_wait_timeout,
       @@max_allowed_packet / 1024 / 1024 AS max_packet_mb;
```
