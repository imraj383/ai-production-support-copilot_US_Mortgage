# Linux Common Commands — Production Support

## 1. Check Disk Usage
```bash
df -h
du -sh /var/log/*
```

## 2. Monitor System Resources
```bash
top -bn1 | head -20
htop
```

## 3. Check Memory Usage
```bash
free -h
cat /proc/meminfo | head -5
```

## 4. View and Search Logs
```bash
tail -f /var/log/syslog
journalctl -u <service> --since "1 hour ago"
grep -i "error\|fatal" /var/log/messages | tail -50
```

## 5. Process Management
```bash
ps aux | grep <process>
kill -9 <PID>
pgrep -af <pattern>
```

## 6. Network Diagnostics
```bash
netstat -tlnp
ss -tlnp
curl -v http://<host>:<port>/health
ping -c 4 <host>
```

## 7. File Operations
```bash
find /path -name "*.log" -mtime +7 -delete
ls -ltrh /var/log/
wc -l <file>
```

## 8. Service Management (systemd)
```bash
systemctl status <service>
systemctl restart <service>
systemctl list-units --failed
```

## 9. Check Open Files and Limits
```bash
lsof -p <PID> | wc -l
ulimit -a
cat /proc/<PID>/limits
```

## 10. CPU and Load Average
```bash
uptime
mpstat -P ALL 1 5
sar -u 1 5
```
