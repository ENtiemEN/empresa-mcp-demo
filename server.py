import os

os.environ.setdefault("FASTMCP_STATELESS_HTTP", "true")

import sqlite3

import httpx
from fastmcp import FastMCP

DB_PATH = os.path.join(os.path.dirname(__file__), "empresa_prueba.db")

mcp = FastMCP(
    name="empresa-mcp",
    instructions=(
        "Servidor MCP de Empresa Prueba (demo Cyanea). "
        "Usa estas tools para responder preguntas de negocio sobre "
        "pedidos, clientes, productos y tipos de cambio en tiempo real."
    ),
)


def _get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@mcp.tool()
def consultar_pedidos(estado: str | None = None) -> list[dict]:
    """
    Devuelve pedidos de la empresa con nombre de cliente y producto.
    Parámetro opcional 'estado': 'pendiente', 'en camino' o 'entregado'.
    Sin filtro devuelve todos los pedidos ordenados por fecha descendente.
    """
    conn = _get_db()
    cur = conn.cursor()
    if estado:
        cur.execute(
            """
            SELECT p.id, c.nombre AS cliente, pr.nombre AS producto,
                   p.cantidad, p.estado, p.fecha
            FROM pedidos p
            JOIN clientes c   ON p.cliente_id  = c.id
            JOIN productos pr ON p.producto_id = pr.id
            WHERE p.estado = ?
            ORDER BY p.fecha DESC
            """,
            (estado,),
        )
    else:
        cur.execute(
            """
            SELECT p.id, c.nombre AS cliente, pr.nombre AS producto,
                   p.cantidad, p.estado, p.fecha
            FROM pedidos p
            JOIN clientes c   ON p.cliente_id  = c.id
            JOIN productos pr ON p.producto_id = pr.id
            ORDER BY p.fecha DESC
            """
        )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


@mcp.tool()
def listar_clientes() -> list[dict]:
    """Devuelve todos los clientes con su empresa, email y ciudad."""
    conn = _get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, empresa, email, ciudad FROM clientes ORDER BY nombre")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


@mcp.tool()
def listar_productos() -> list[dict]:
    """Devuelve todos los productos con categoría, precio en EUR y stock actual."""
    conn = _get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, nombre, categoria, precio, stock FROM productos ORDER BY categoria, nombre"
    )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


@mcp.tool()
def resumen_negocio() -> dict:
    """
    Genera un resumen ejecutivo del negocio:
    total de pedidos, desglose por estado, y productos con stock bajo (menos de 10 unidades).
    """
    conn = _get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM pedidos")
    total_pedidos = cur.fetchone()[0]

    cur.execute("SELECT estado, COUNT(*) AS total FROM pedidos GROUP BY estado ORDER BY estado")
    por_estado = {row["estado"]: row["total"] for row in cur.fetchall()}

    cur.execute(
        "SELECT nombre, stock FROM productos WHERE stock < 10 ORDER BY stock ASC"
    )
    stock_bajo = [dict(row) for row in cur.fetchall()]

    conn.close()
    return {
        "total_pedidos": total_pedidos,
        "por_estado": por_estado,
        "productos_stock_bajo": stock_bajo,
    }


@mcp.tool()
async def tipo_de_cambio(moneda: str) -> dict:
    """
    Consulta el tipo de cambio actual de EUR a otra moneda usando datos en tiempo real.
    Ejemplos de 'moneda': 'USD', 'GBP', 'JPY', 'MXN', 'COP'.
    """
    moneda = moneda.upper().strip()
    url = f"https://api.frankfurter.app/latest?from=EUR&to={moneda}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()
    return {
        "base": data["base"],
        "moneda_destino": moneda,
        "tasa": data["rates"].get(moneda),
        "fecha": data["date"],
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port)
