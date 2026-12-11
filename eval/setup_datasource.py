"""Re-apply runtime setup lost on H2 restart: datasource URL, table
selection, schema initialization, business-term vector refresh."""
import json
import urllib.request

BASE = "http://localhost:8065"
TABLES = ["users", "products", "orders", "order_items", "categories", "product_categories"]


def call(method, path, body=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else b""
    req = urllib.request.Request(
        BASE + path, data=data if method != "GET" else None,
        headers={"Content-Type": "application/json"}, method=method,
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        text = resp.read().decode("utf-8", "replace")
        print(method, path, resp.status, text[:160].replace("\n", " "))
        return json.loads(text) if text else None


call("PUT", "/api/datasource/3", {
    "id": 3, "name": "product_db", "type": "h2", "host": "nl2sql_database", "port": 0,
    "databaseName": "product_db", "username": "root", "password": "root",
    "connectionUrl": "jdbc:h2:mem:nl2sql_database;DB_CLOSE_DELAY=-1;DATABASE_TO_LOWER=true;MODE=MySQL;DB_CLOSE_ON_EXIT=FALSE",
    "status": "active",
})
call("POST", "/api/datasource/3/test")
call("GET", "/api/agent/1/datasources")
call("PUT", "/api/agent/1/datasources/toggle", {"datasourceId": 3, "isActive": True})
call("POST", "/api/agent/1/datasources/tables", {"datasourceId": 3, "tables": TABLES})
call("POST", "/api/agent/1/datasources/init")
call("POST", "/api/business-knowledge/refresh-vector-store?agentId=1")
print("SETUP DONE")
