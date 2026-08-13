# IBM MQ Troubleshooting Guide — Production Support

## Quick Reference: Common MQ Error Codes

| Error Code | Constant | Summary |
|-----------|----------|---------|
| 2002 | MQRC_INHIBIT_VALUE_ERROR | PUT or GET inhibited on queue |
| 2009 | MQRC_CONNECTION_BROKEN | Connection lost mid-operation |
| 2016 | MQRC_GET_INHIBITED | GET operations disabled on queue |
| 2030 | MQRC_MSG_TOO_BIG_FOR_Q | Message exceeds queue max message length |
| 2033 | MQRC_NO_MSG_AVAILABLE | No message matching criteria on queue |
| 2035 | MQRC_NOT_AUTHORIZED | User lacks required permissions |
| 2053 | MQRC_Q_FULL | Queue has reached max depth |
| 2058 | MQRC_Q_MGR_NAME_ERROR | Queue manager name incorrect |
| 2059 | MQRC_Q_MGR_NOT_AVAILABLE | Queue manager not reachable or not running |
| 2085 | MQRC_UNKNOWN_OBJECT_NAME | Queue or topic does not exist |
| 2538 | MQRC_HOST_NOT_AVAILABLE | Host unreachable |

## General Troubleshooting Workflow

### Step 1: Identify the Error
```bash
# Check application logs for MQ reason codes
grep -i "MQRC\|reason code\|2035\|2059\|2009" /path/to/app.log
```

### Step 2: Check Queue Manager Health
```bash
# List all queue managers and their status
dspmq

# Display queue manager details
echo "DISPLAY QMGR ALL" | runmqsc <QMGR_NAME>

# Check listener status
echo "DISPLAY LSSTATUS(*) ALL" | runmqsc <QMGR_NAME>
```

### Step 3: Check Channel Status
```bash
# Display all channel statuses
echo "DISPLAY CHSTATUS(*)" | runmqsc <QMGR_NAME>

# Find channels in retry or stopped state
echo "DISPLAY CHSTATUS(*) WHERE(STATUS EQ RETRYING)" | runmqsc <QMGR_NAME>
echo "DISPLAY CHSTATUS(*) WHERE(STATUS EQ STOPPED)" | runmqsc <QMGR_NAME>
```

### Step 4: Check Queue Depth
```bash
# Display current depth of all queues
echo "DISPLAY QLOCAL(*) CURDEPTH MAXDEPTH" | runmqsc <QMGR_NAME>

# Find full queues
echo "DISPLAY QLOCAL(*) WHERE(CURDEPTH GE MAXDEPTH)" | runmqsc <QMGR_NAME>
```

### Step 5: Review Error Logs
```bash
# Queue manager error logs
tail -200 /var/mqm/qmgrs/<QMGR_NAME>/errors/AMQERR01.LOG

# System-wide MQ error logs
tail -200 /var/mqm/errors/AMQERR01.LOG
```

## Common Production Scenarios

### Queue Full (MQRC 2053)
```bash
# Check current and max depth
echo "DISPLAY QLOCAL(<QUEUE_NAME>) CURDEPTH MAXDEPTH" | runmqsc <QMGR_NAME>

# Increase max depth (if appropriate)
echo "ALTER QLOCAL(<QUEUE_NAME>) MAXDEPTH(100000)" | runmqsc <QMGR_NAME>

# Check if consuming application is running
echo "DISPLAY QSTATUS(<QUEUE_NAME>) IPPROCS OPPROCS" | runmqsc <QMGR_NAME>
```

### Dead Letter Queue Messages
```bash
# Check DLQ depth
echo "DISPLAY QLOCAL(SYSTEM.DEAD.LETTER.QUEUE) CURDEPTH" | runmqsc <QMGR_NAME>

# Browse DLQ messages with amqsbcg
/opt/mqm/samp/bin/amqsbcg SYSTEM.DEAD.LETTER.QUEUE <QMGR_NAME>
```

### Stuck Messages
```bash
# Check if messages are locked by uncommitted transactions
echo "DISPLAY QSTATUS(<QUEUE_NAME>) TYPE(HANDLE) ALL" | runmqsc <QMGR_NAME>

# Check for long-running uncommitted units of work
echo "DISPLAY CONN(*) TYPE(CONN) WHERE(UOWSTATE EQ UNRESOLVED)" | runmqsc <QMGR_NAME>

# Resolve in-doubt transaction
echo "RESOLVE CHANNEL(<CHANNEL_NAME>) ACTION(COMMIT)" | runmqsc <QMGR_NAME>
```

### SSL/TLS Issues
```bash
# Display channel SSL configuration
echo "DISPLAY CHANNEL(<CHANNEL_NAME>) SSLCIPH SSLPEER CERTLABL" | runmqsc <QMGR_NAME>

# Check certificate in the key database
runmqakm -cert -list -db /var/mqm/qmgrs/<QMGR_NAME>/ssl/key.kdb -stashed

# Refresh SSL cache after certificate changes
echo "REFRESH SECURITY TYPE(SSL)" | runmqsc <QMGR_NAME>
```

## Key MQ Commands Reference

| Action | Command |
|--------|---------|
| Start queue manager | `strmqm <QMGR>` |
| Stop queue manager (quiesce) | `endmqm -c <QMGR>` |
| Stop queue manager (immediate) | `endmqm -i <QMGR>` |
| Start listener | `runmqlsr -t TCP -m <QMGR> -p <PORT>` |
| Open MQ console | `runmqsc <QMGR>` |
| Display queue depth | `echo "DISPLAY QLOCAL(<Q>) CURDEPTH" \| runmqsc <QMGR>` |
| Clear a queue | `echo "CLEAR QLOCAL(<Q>)" \| runmqsc <QMGR>` |
| Refresh security | `echo "REFRESH SECURITY(*)" \| runmqsc <QMGR>` |
| Check MQ version | `dspmqver` |

## Log Locations

| Log | Path |
|-----|------|
| QM error log | `/var/mqm/qmgrs/<QMGR>/errors/AMQERR01.LOG` |
| System error log | `/var/mqm/errors/AMQERR01.LOG` |
| FDC files | `/var/mqm/errors/AMQ*.FDC` |
| QM ini | `/var/mqm/qmgrs/<QMGR>/qm.ini` |

## Escalation Checklist
1. Queue manager name, host, port, and channel.
2. Exact error code and timestamp.
3. Last 100 lines of `AMQERR01.LOG`.
4. Output of `dspmq` and `dspmqver`.
5. Channel status output.
6. Network connectivity test results (ping, telnet).
