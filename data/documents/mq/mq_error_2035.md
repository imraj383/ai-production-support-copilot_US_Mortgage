# IBM MQ Error 2035 — MQRC_NOT_AUTHORIZED

## Error Code
- **Reason Code:** 2035 (0x000007F3)
- **Constant:** MQRC_NOT_AUTHORIZED

## Description
The user is not authorized to perform the requested operation. This is one of the most common MQ errors in production and indicates a security/permission failure.

## Common Causes

1. **User not in the MQ group**
   - The connecting user ID is not a member of the `mqm` group (or equivalent).

2. **Channel authentication (CHLAUTH) rules blocking access**
   - Default CHLAUTH rules block administrative access from remote clients.

3. **Object authority records (OAR) missing**
   - The user lacks `connect`, `inq`, `put`, or `get` permissions on the queue manager or queue.

4. **CONNAUTH configuration**
   - Connection authentication is enabled and valid credentials were not supplied.

5. **Privileged user blocked**
   - MQ 8.0+ blocks connections from privileged/admin users over SVRCONN channels by default.

6. **SSL/TLS certificate mismatch**
   - Client certificate DN does not match the SSLPEER filter on the channel.

## Diagnostic Steps

```bash
# Check channel authentication rules
echo "DISPLAY CHLAUTH(*)" | runmqsc <QMGR_NAME>

# Check authority records for the user on the queue manager
dmpmqaut -m <QMGR_NAME> -t qmgr -p <USER_ID>

# Check authority records for a specific queue
dmpmqaut -m <QMGR_NAME> -t queue -n <QUEUE_NAME> -p <USER_ID>

# Check CONNAUTH settings
echo "DISPLAY QMGR CONNAUTH" | runmqsc <QMGR_NAME>

# Review the authority service logs
cat /var/mqm/qmgrs/<QMGR_NAME>/errors/AMQERR01.LOG | grep -i "AMQ9557\|AMQ9776\|2035"

# Check what CHLAUTH rule matched
echo "DISPLAY CHLAUTH(<CHANNEL_NAME>) MATCH(RUNCHECK) CLNTUSER('<USER>') ADDRESS('<IP>')" | runmqsc <QMGR_NAME>
```

## Resolution

1. **Grant queue manager connect authority:**
   ```bash
   setmqaut -m <QMGR_NAME> -t qmgr -p <USER_ID> +connect +inq
   ```

2. **Grant queue-level authority:**
   ```bash
   setmqaut -m <QMGR_NAME> -t queue -n <QUEUE_NAME> -p <USER_ID> +put +get +browse +inq
   ```

3. **Adjust CHLAUTH rules (if appropriate):**
   ```
   SET CHLAUTH('<CHANNEL_NAME>') TYPE(ADDRESSMAP) ADDRESS('<CLIENT_IP>') USERSRC(CHANNEL)
   ```

4. **Configure CONNAUTH with an AUTHINFO object:**
   ```
   DEFINE AUTHINFO('USE.OS') AUTHTYPE(IDPWOS) CHCKCLNT(OPTIONAL)
   ALTER QMGR CONNAUTH('USE.OS')
   REFRESH SECURITY TYPE(CONNAUTH)
   ```

5. **Refresh security after changes:**
   ```bash
   echo "REFRESH SECURITY(*)" | runmqsc <QMGR_NAME>
   ```

## Important Notes
- Never disable security entirely in production. Use targeted CHLAUTH and OAR grants.
- Always verify the effective user ID — MQ may map the client user via MCAUSER on the channel.

## Related Errors
- **2063 (MQRC_SECURITY_ERROR):** General security failure.
- **2064 (MQRC_SECURITY_MECHANISM_UNAVAILABLE):** Security service not available.
