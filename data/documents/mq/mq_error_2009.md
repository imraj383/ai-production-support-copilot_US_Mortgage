# IBM MQ Error 2009 — MQRC_CONNECTION_BROKEN

## Error Code
- **Reason Code:** 2009 (0x000007D9)
- **Constant:** MQRC_CONNECTION_BROKEN

## Description
The connection to the queue manager has been lost. This typically occurs mid-operation when a previously established connection is unexpectedly severed.

## Common Causes

1. **Queue manager shutdown or crash**
   - The queue manager was stopped (immediate or preemptive) while clients were connected.

2. **Network interruption**
   - Transient network failure, firewall timeout, or load balancer idle-connection drop.

3. **Channel timeout (DISCINT / HBINT)**
   - The server-connection channel disconnected the client due to inactivity.

4. **TCP keepalive settings**
   - OS-level or MQ-level keepalive interval too aggressive or too lenient.

5. **Channel agent process failure**
   - The MQ channel agent (amqrmppa) process crashed or was killed.

6. **Resource exhaustion on the MQ server**
   - Out of memory, file descriptor limits, or thread limits on the queue manager host.

## Diagnostic Steps

```bash
# Check queue manager status
dspmq

# Review error logs for connection drop details
tail -200 /var/mqm/qmgrs/<QMGR_NAME>/errors/AMQERR01.LOG

# Check for channel agent crashes
grep -i "amqrmppa\|AMQ9208\|AMQ9999" /var/mqm/qmgrs/<QMGR_NAME>/errors/AMQERR01.LOG

# Check channel status for broken channels
echo "DISPLAY CHSTATUS(*) WHERE(STATUS EQ STOPPED)" | runmqsc <QMGR_NAME>

# Check DISCINT and HBINT on the channel
echo "DISPLAY CHANNEL(<CHANNEL_NAME>) DISCINT HBINT" | runmqsc <QMGR_NAME>

# Check network connectivity
ping <MQ_HOST>
netstat -an | grep <MQ_PORT>

# Check OS-level TCP keepalive
sysctl net.ipv4.tcp_keepalive_time
sysctl net.ipv4.tcp_keepalive_intvl
```

## Resolution

1. **Implement reconnection logic in the application:**
   - Use MQ automatic client reconnection: set `DEFRECON(YES)` on the channel.
   ```
   ALTER CHANNEL(<CHANNEL_NAME>) CHLTYPE(CLNTCONN) DEFRECON(YES)
   ```

2. **Tune heartbeat interval to detect dead connections:**
   ```
   ALTER CHANNEL(<CHANNEL_NAME>) CHLTYPE(SVRCONN) HBINT(30)
   ```

3. **Adjust disconnect interval for idle clients:**
   ```
   ALTER CHANNEL(<CHANNEL_NAME>) CHLTYPE(SVRCONN) DISCINT(0)
   ```
   Setting `DISCINT(0)` prevents server-side idle disconnection.

4. **Tune TCP keepalive on the OS:**
   ```bash
   sysctl -w net.ipv4.tcp_keepalive_time=60
   sysctl -w net.ipv4.tcp_keepalive_intvl=10
   sysctl -w net.ipv4.tcp_keepalive_probes=6
   ```

5. **Configure MQ-level keepalive:**
   Add to `qm.ini` under the `TCP` stanza:
   ```
   TCP:
     KeepAlive=YES
   ```

6. **Monitor and restart failed channel agents:**
   ```bash
   echo "STOP CHANNEL(<CHANNEL_NAME>)" | runmqsc <QMGR_NAME>
   echo "START CHANNEL(<CHANNEL_NAME>)" | runmqsc <QMGR_NAME>
   ```

## Application Best Practices
- Always handle MQRC 2009 with retry logic and exponential backoff.
- Use connection pooling with health checks to detect stale connections early.
- Log the full exception including the linked exception for root cause details.

## Related Errors
- **2059 (MQRC_Q_MGR_NOT_AVAILABLE):** Cannot connect at all.
- **2162 (MQRC_Q_MGR_STOPPING):** Queue manager is shutting down.
- **2223 (MQRC_RECONNECT_FAILED):** Automatic reconnect attempt failed.
