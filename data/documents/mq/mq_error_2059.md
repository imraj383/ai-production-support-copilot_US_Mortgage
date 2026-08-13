# IBM MQ Error 2059 — MQRC_Q_MGR_NOT_AVAILABLE

## Error Code
- **Reason Code:** 2059 (0x0000080B)
- **Constant:** MQRC_Q_MGR_NOT_AVAILABLE

## Description
The queue manager is not available for connection. The application attempted to connect to a queue manager, but the queue manager is not running or is not reachable.

## Common Causes

1. **Queue manager not running**
   - The queue manager process has stopped or was never started.

2. **Listener not running**
   - The MQ listener on the target host/port is not active.

3. **Network connectivity issues**
   - Firewall blocking the MQ port (default 1414).
   - DNS resolution failure for the queue manager hostname.

4. **Incorrect connection parameters**
   - Wrong hostname, port, or queue manager name in the connection string.

5. **Channel not defined or inactive**
   - The server-connection (SVRCONN) channel does not exist or is stopped.

6. **Max channels reached**
   - The queue manager has hit its maximum channel instance limit.

## Diagnostic Steps

```bash
# Check if the queue manager is running
dspmq

# Start the queue manager if stopped
strmqm <QMGR_NAME>

# Check the listener status
echo "DISPLAY LSSTATUS(*)" | runmqsc <QMGR_NAME>

# Start the listener
echo "START LISTENER(<LISTENER_NAME>)" | runmqsc <QMGR_NAME>

# Verify the channel is defined and active
echo "DISPLAY CHANNEL(<CHANNEL_NAME>)" | runmqsc <QMGR_NAME>

# Test network connectivity
ping <MQ_HOST>
telnet <MQ_HOST> <MQ_PORT>

# Check MQ error logs
cat /var/mqm/qmgrs/<QMGR_NAME>/errors/AMQERR01.LOG | tail -100
```

## Resolution

1. Start the queue manager: `strmqm <QMGR_NAME>`
2. Start the listener: `runmqlsr -t TCP -m <QMGR_NAME> -p <PORT>`
3. Verify channel definition exists and is not stopped.
4. Confirm network/firewall rules allow traffic on the MQ port.
5. If max channels reached, increase `MAXCHL` and `MAXINST` on the channel:
   ```
   ALTER QMGR MAXCHL(500)
   ALTER CHANNEL(<CHANNEL_NAME>) CHLTYPE(SVRCONN) MAXINST(200) MAXINSTC(100)
   ```

## Related Errors
- **2058 (MQRC_Q_MGR_NAME_ERROR):** Queue manager name is incorrect.
- **2538 (MQRC_HOST_NOT_AVAILABLE):** Host cannot be reached.
- **2540 (MQRC_UNKNOWN_CHANNEL_NAME):** Channel name not found.
