"""
SQLite Audit and Sync Repository

Stores sync run metadata, audit logs, and sync state.
"""
import sqlite3
from datetime import datetime
from typing import Optional


def get_db_path(wiki_root: str) -> str:
    """Get path to SQLite database."""
    return f"{wiki_root}/.sqlite/audit.db"


def init_db(wiki_root: str) -> None:
    """Initialize the SQLite database schema."""
    import os
    db_path = get_db_path(wiki_root)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Sync runs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sync_runs (
            id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            status TEXT NOT NULL,
            started_at TEXT NOT NULL,
            completed_at TEXT,
            error TEXT,
            changes_detected INTEGER DEFAULT 0,
            changes_applied INTEGER DEFAULT 0,
            metadata TEXT
        )
    """)
    
    # Audit log table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            operation TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id TEXT,
            details TEXT,
            user_id TEXT
        )
    """)
    
    # Proposed changes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proposed_changes (
            id TEXT PRIMARY KEY,
            sync_run_id TEXT NOT NULL,
            change_type TEXT NOT NULL,
            path TEXT NOT NULL,
            content TEXT,
            previous_content TEXT,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (sync_run_id) REFERENCES sync_runs(id)
        )
    """)
    
    # Indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sync_runs_provider ON sync_runs(provider)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_audit_log_timestamp ON audit_log(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposed_changes_sync ON proposed_changes(sync_run_id)")
    
    conn.commit()
    conn.close()


class AuditRepository:
    """Repository for audit log operations."""
    
    def __init__(self, wiki_root: str):
        self.db_path = get_db_path(wiki_root)
    
    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)
    
    def log_operation(
        self,
        operation: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        details: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> int:
        """
        Log an operation to the audit log.
        
        Returns the log entry ID.
        """
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO audit_log (timestamp, operation, entity_type, entity_id, details, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.utcnow().isoformat() + 'Z',
            operation,
            entity_type,
            entity_id,
            details,
            user_id
        ))
        
        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return entry_id
    
    def get_audit_log(
        self,
        limit: int = 100,
        offset: int = 0,
        entity_type: Optional[str] = None
    ) -> list[dict]:
        """Get audit log entries."""
        conn = self._connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if entity_type:
            cursor.execute("""
                SELECT * FROM audit_log 
                WHERE entity_type = ?
                ORDER BY timestamp DESC
                LIMIT ? OFFSET ?
            """, (entity_type, limit, offset))
        else:
            cursor.execute("""
                SELECT * FROM audit_log 
                ORDER BY timestamp DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]


class SyncRepository:
    """Repository for sync run operations."""
    
    def __init__(self, wiki_root: str):
        self.db_path = get_db_path(wiki_root)
    
    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)
    
    def create_sync_run(
        self,
        provider: str,
        sync_id: Optional[str] = None
    ) -> str:
        """Create a new sync run record."""
        import uuid
        sync_id = sync_id or str(uuid.uuid4())
        
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sync_runs (id, provider, status, started_at, changes_detected)
            VALUES (?, ?, 'running', ?, 0)
        """, (sync_id, provider, datetime.utcnow().isoformat() + 'Z'))
        
        conn.commit()
        conn.close()
        
        return sync_id
    
    def update_sync_run(
        self,
        sync_id: str,
        status: Optional[str] = None,
        error: Optional[str] = None,
        changes_detected: Optional[int] = None,
        changes_applied: Optional[int] = None
    ) -> None:
        """Update a sync run."""
        conn = self._connect()
        cursor = conn.cursor()
        
        updates = []
        values = []
        
        if status:
            updates.append("status = ?")
            values.append(status)
        if error is not None:
            updates.append("error = ?")
            values.append(error)
        if changes_detected is not None:
            updates.append("changes_detected = ?")
            values.append(changes_detected)
        if changes_applied is not None:
            updates.append("changes_applied = ?")
            values.append(changes_applied)
        
        if status in ('completed', 'failed'):
            updates.append("completed_at = ?")
            values.append(datetime.utcnow().isoformat() + 'Z')
        
        if updates:
            values.append(sync_id)
            cursor.execute(f"""
                UPDATE sync_runs SET {', '.join(updates)}
                WHERE id = ?
            """, values)
            conn.commit()
        
        conn.close()
    
    def get_sync_run(self, sync_id: str) -> Optional[dict]:
        """Get a sync run by ID."""
        conn = self._connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM sync_runs WHERE id = ?", (sync_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_recent_sync_runs(self, provider: Optional[str] = None, limit: int = 10) -> list[dict]:
        """Get recent sync runs."""
        conn = self._connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if provider:
            cursor.execute("""
                SELECT * FROM sync_runs 
                WHERE provider = ?
                ORDER BY started_at DESC
                LIMIT ?
            """, (provider, limit))
        else:
            cursor.execute("""
                SELECT * FROM sync_runs 
                ORDER BY started_at DESC
                LIMIT ?
            """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
