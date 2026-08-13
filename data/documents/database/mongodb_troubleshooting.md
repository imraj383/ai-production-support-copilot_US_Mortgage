# MongoDB Troubleshooting — Production Support

## Common Errors

| Error | Description |
|-------|-------------|
| 11000 | Duplicate key error |
| 13 | Unauthorized / not authorized |
| 11600 | Interrupted at shutdown |
| 50 | ExceededTimeLimit (query timeout) |
| 262 | ExceededMemoryLimit (sort exceeds RAM) |
| 6 | HostUnreachable |
| 7 | HostNotFound |
| 89 | NetworkTimeout |
| 91 | ShutdownInProgress |
| 10107 | NotWritablePrimary (write to secondary) |

## Diagnostic Steps

### Check Server Status
```bash
# Check if mongod is running
systemctl status mongod
mongosh --eval "db.adminCommand('ping')"

# Server status summary
mongosh --eval "db.serverStatus().connections"
mongosh --eval "db.serverStatus().opcounters"
```

### Connection Issues
```bash
# Test connectivity
mongosh "mongodb://<HOST>:<PORT>/<DB>" --eval "db.getName()"

# Check current connections
mongosh --eval "db.serverStatus().connections"
# { current: 45, available: 51155, totalCreated: 1200 }

# Check max connections
mongosh --eval "db.adminCommand({getParameter: 1, maxIncomingConnections: 1})"
```

### Slow Queries and Profiling
```javascript
// Enable profiling (level 1 = slow queries only)
db.setProfilingLevel(1, { slowms: 100 })

// View slow queries
db.system.profile.find().sort({ ts: -1 }).limit(10).pretty()

// Find currently running operations over 5 seconds
db.currentOp({ "secs_running": { $gt: 5 }, "op": { $ne: "none" } })

// Kill a long-running operation
db.killOp(<opId>)
```

### Lock Analysis
```javascript
// Check lock info in server status
db.serverStatus().globalLock

// Current operations waiting for locks
db.currentOp({ "waitingForLock": true })

// Lock stats by collection
db.serverStatus().locks
```

### Replica Set Health
```javascript
// Replica set status
rs.status()

// Key fields:
// - members[].stateStr: PRIMARY, SECONDARY, ARBITER
// - members[].health: 1 = up
// - members[].optimeDate: last oplog entry applied

// Replication lag
rs.printReplicationInfo()
rs.printSecondaryReplicationInfo()

// Step down primary (for maintenance)
rs.stepDown(120)
```

### Disk and Storage
```javascript
// Database sizes
db.adminCommand("listDatabases")

// Collection stats
db.<collection>.stats()

// Storage stats with index sizes
db.<collection>.stats().indexSizes

// Compact a collection (reclaim space)
db.runCommand({ compact: "<collection>" })
```

### Index Analysis
```javascript
// List indexes on a collection
db.<collection>.getIndexes()

// Index usage stats
db.<collection>.aggregate([{ $indexStats: {} }])

// Find queries not using indexes (check explain plans)
db.<collection>.find(<query>).explain("executionStats")
// Look for: stage: "COLLSCAN" (bad) vs "IXSCAN" (good)

// Create missing index
db.<collection>.createIndex({ field: 1 }, { background: true })
```

### Memory Usage
```javascript
// WiredTiger cache usage
db.serverStatus().wiredTiger.cache

// Key metrics:
// "bytes currently in the cache"
// "maximum bytes configured"
// "pages evicted"

// Check configured cache size
db.adminCommand({ getParameter: 1, wiredTigerCacheSizeGB: 1 })
```

### Sharding Issues
```javascript
// Sharding status overview
sh.status()

// Check balancer state
sh.isBalancerRunning()
sh.getBalancerState()

// Chunk distribution
db.chunks.aggregate([
    { $group: { _id: "$shard", count: { $sum: 1 } } },
    { $sort: { count: -1 } }
])

// Enable/disable balancer
sh.startBalancer()
sh.stopBalancer()
```

## Log Locations
```bash
# Default log path
/var/log/mongodb/mongod.log

# Check log path from config
grep -i "logpath\|systemLog" /etc/mongod.conf

# Rotate logs
mongosh --eval "db.adminCommand({ logRotate: 1 })"

# Filter errors in log
grep -i "error\|fatal\|assert" /var/log/mongodb/mongod.log | tail -50
```

## Key Configuration (mongod.conf)
```yaml
storage:
  dbPath: /var/lib/mongo
  wiredTiger:
    engineConfig:
      cacheSizeGB: 4

net:
  port: 27017
  maxIncomingConnections: 65536

operationProfiling:
  slowOpThresholdMs: 100
  mode: slowOp

setParameter:
  cursorTimeoutMillis: 600000
```

## Emergency Procedures

### Reclaim Disk Space
```javascript
// Drop old/temp collections
db.<temp_collection>.drop()

// Compact (requires lock, schedule during maintenance)
db.runCommand({ compact: "<collection>" })
```

### Force Replica Set Reconfiguration
```javascript
// Use when majority is lost (DANGEROUS — data loss risk)
cfg = rs.conf()
cfg.members = [cfg.members[0]]  // keep only surviving node
rs.reconfig(cfg, { force: true })
```
