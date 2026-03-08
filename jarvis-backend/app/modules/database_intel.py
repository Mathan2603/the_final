"""JARVIS Database Intelligence Module - DB management, queries, optimization."""
import sqlite3


class DatabaseIntelligence:
    """Manages databases, runs queries, and optimizes performance."""

    def __init__(self):
        self.databases: dict[str, str] = {"default": ":memory:"}
        self._init_default()

    def _init_default(self):
        """Initialize default in-memory database with sample data."""
        conn = sqlite3.connect(self.databases["default"])
        conn.execute("""CREATE TABLE IF NOT EXISTS sample_data (
            id INTEGER PRIMARY KEY, name TEXT, value REAL, category TEXT
        )""")
        sample = [
            (1, "Item A", 100.5, "electronics"),
            (2, "Item B", 250.0, "clothing"),
            (3, "Item C", 75.25, "electronics"),
            (4, "Item D", 320.0, "furniture"),
            (5, "Item E", 45.99, "clothing"),
        ]
        conn.executemany("INSERT OR IGNORE INTO sample_data VALUES (?, ?, ?, ?)", sample)
        conn.commit()
        conn.close()

    def execute_query(self, query: str, database: str = "default") -> dict:
        """Execute a SQL query."""
        db_path = self.databases.get(database, ":memory:")

        # Safety check
        dangerous = ["DROP DATABASE", "DROP TABLE", "TRUNCATE", "ALTER SYSTEM"]
        for d in dangerous:
            if d.upper() in query.upper():
                return {"status": "blocked", "message": f"Dangerous operation blocked: {d}"}

        try:
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query)

            if query.strip().upper().startswith("SELECT"):
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
                conn.close()
                return {
                    "status": "success",
                    "query": query,
                    "results": results,
                    "row_count": len(results),
                    "columns": list(results[0].keys()) if results else []
                }
            else:
                conn.commit()
                affected = cursor.rowcount
                conn.close()
                return {
                    "status": "success",
                    "query": query,
                    "rows_affected": affected
                }
        except Exception as e:
            return {"status": "error", "query": query, "message": str(e)}

    def create_database(self, name: str, schema_def: dict) -> dict:
        """Create a new database with schema."""
        import os
        db_dir = os.path.expanduser("~/jarvis-workspace/databases")
        os.makedirs(db_dir, exist_ok=True)
        db_path = os.path.join(db_dir, f"{name}.db")

        try:
            conn = sqlite3.connect(db_path)
            for table_name, columns in schema_def.items():
                col_defs = ", ".join([f"{col} {dtype}" for col, dtype in columns.items()])
                conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({col_defs})")
            conn.commit()
            conn.close()

            self.databases[name] = db_path
            return {
                "status": "success",
                "database": name,
                "path": db_path,
                "tables": list(schema_def.keys())
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_schema(self, database: str = "default") -> dict:
        """Get database schema."""
        db_path = self.databases.get(database, ":memory:")
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {}
            for row in cursor.fetchall():
                table_name = row[0]
                col_cursor = conn.execute(f"PRAGMA table_info({table_name})")
                tables[table_name] = [
                    {"name": col[1], "type": col[2], "nullable": not col[3], "primary_key": bool(col[5])}
                    for col in col_cursor.fetchall()
                ]
            conn.close()
            return {"status": "success", "database": database, "tables": tables}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def optimize_query(self, query: str) -> dict:
        """Analyze and suggest query optimizations."""
        suggestions = []
        upper_query = query.upper()

        if "SELECT *" in upper_query:
            suggestions.append("Specify explicit columns instead of SELECT *")
        if "WHERE" not in upper_query and "SELECT" in upper_query:
            suggestions.append("Consider adding WHERE clause to filter results")
        if "INDEX" not in upper_query and "JOIN" in upper_query:
            suggestions.append("Ensure JOIN columns are indexed for better performance")
        if "LIKE '%'" in upper_query:
            suggestions.append("Leading wildcards in LIKE prevent index usage")
        if not suggestions:
            suggestions.append("Query appears well-optimized")

        return {
            "original_query": query,
            "suggestions": suggestions,
            "optimization_score": max(100 - len(suggestions) * 15, 40)
        }

    def get_databases(self) -> list[dict]:
        """List all databases."""
        return [
            {"name": name, "path": path, "type": "memory" if path == ":memory:" else "file"}
            for name, path in self.databases.items()
        ]


database_intelligence = DatabaseIntelligence()
