# Oracle Database Troubleshooting — Production Support

## Common Oracle Errors

| ORA Code | Description |
|----------|-------------|
| ORA-00001 | Unique constraint violated |
| ORA-00054 | Resource busy and acquire with NOWAIT specified |
| ORA-00942 | Table or view does not exist |
| ORA-01017 | Invalid username/password; logon denied |
| ORA-01034 | Oracle not available |
| ORA-01555 | Snapshot too old |
| ORA-04031 | Unable to allocate shared memory |
| ORA-12154 | TNS: could not resolve the connect identifier |
| ORA-12541 | TNS: no listener |
| ORA-00060 | Deadlock detected |

## Diagnostic Steps

### Check Instance Status
```sql
SELECT INSTANCE_NAME, STATUS, DATABASE_STATUS FROM V$INSTANCE;
SELECT NAME, OPEN_MODE, LOG_MODE FROM V$DATABASE;
```

### Tablespace Usage
```sql
SELECT df.tablespace_name,
       ROUND(df.bytes / 1024 / 1024) AS size_mb,
       ROUND((df.bytes - NVL(fs.bytes, 0)) / 1024 / 1024) AS used_mb,
       ROUND(NVL(fs.bytes, 0) / 1024 / 1024) AS free_mb,
       ROUND((df.bytes - NVL(fs.bytes, 0)) / df.bytes * 100, 2) AS pct_used
FROM (SELECT tablespace_name, SUM(bytes) bytes FROM dba_data_files GROUP BY tablespace_name) df
LEFT JOIN (SELECT tablespace_name, SUM(bytes) bytes FROM dba_free_space GROUP BY tablespace_name) fs
ON df.tablespace_name = fs.tablespace_name
ORDER BY pct_used DESC;
```

### Blocking Sessions
```sql
SELECT s1.sid AS blocking_sid, s1.serial# AS blocking_serial,
       s1.username AS blocking_user, s1.program AS blocking_program,
       s2.sid AS blocked_sid, s2.serial# AS blocked_serial,
       s2.username AS blocked_user
FROM v$lock l1
JOIN v$session s1 ON s1.sid = l1.sid
JOIN v$lock l2 ON l1.id1 = l2.id1 AND l1.id2 = l2.id2 AND l2.request > 0
JOIN v$session s2 ON s2.sid = l2.sid
WHERE l1.block = 1;
```

### Long Running Queries
```sql
SELECT s.sid, s.serial#, s.username, s.program,
       q.sql_text,
       ROUND(s.last_call_et / 60, 2) AS minutes_running
FROM v$session s
JOIN v$sql q ON s.sql_id = q.sql_id
WHERE s.status = 'ACTIVE' AND s.type = 'USER'
ORDER BY s.last_call_et DESC;
```

### Kill a Session
```sql
ALTER SYSTEM KILL SESSION 'sid,serial#' IMMEDIATE;
```

## Alert Log Location
```bash
# Default path
$ORACLE_BASE/diag/rdbms/<db_name>/<instance_name>/trace/alert_<instance_name>.log

# Query from DB
SELECT VALUE FROM V$DIAG_INFO WHERE NAME = 'Diag Trace';
```

## Connection Issues (ORA-12541 / ORA-12154)
```bash
# Check listener status
lsnrctl status

# Start listener
lsnrctl start

# Test TNS connectivity
tnsping <SERVICE_NAME>

# Verify tnsnames.ora
cat $ORACLE_HOME/network/admin/tnsnames.ora
```

## Performance Baseline Queries
```sql
-- Active session count
SELECT COUNT(*) FROM v$session WHERE status = 'ACTIVE' AND type = 'USER';

-- SGA usage
SELECT * FROM v$sga;

-- Top wait events
SELECT event, total_waits, time_waited_micro / 1000000 AS time_waited_sec
FROM v$system_event
WHERE wait_class != 'Idle'
ORDER BY time_waited_micro DESC
FETCH FIRST 10 ROWS ONLY;
```
