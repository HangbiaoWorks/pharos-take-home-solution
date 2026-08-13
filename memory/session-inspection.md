# Inspecting a running Crush session without killing it

- `ps` / `pgrep -P <pid>` — children; `lsof -p <pid>` — open files/TCP;
  `sample <pid>` — stack
- `.crush/crush.db` (SQLite, WAL): `sqlite3 -readonly` on
  `sessions`/`messages`/`todos` — read other sessions' messages and todo lists
- `.crush/logs/crush.log` and file mtimes for activity
- Both `~/.crush/crush.db` (global) and project `.crush/crush.db` exist
