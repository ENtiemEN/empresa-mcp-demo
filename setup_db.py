import sqlite3

conn = sqlite3.connect("empresa_prueba.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    nombre TEXT,
    empresa TEXT,
    email TEXT,
    ciudad TEXT
);

CREATE TABLE productos (
    id INTEGER PRIMARY KEY,
    nombre TEXT,
    categoria TEXT,
    precio REAL,
    stock INTEGER
);

CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER,
    producto_id INTEGER,
    cantidad INTEGER,
    estado TEXT,
    fecha TEXT,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

INSERT INTO clientes VALUES
(1, 'Laura Martínez', 'Constructora del Norte', 'laura@cdnorte.com', 'Madrid'),
(2, 'Carlos Romero', 'Distribuciones Romero', 'carlos@distromero.com', 'Barcelona'),
(3, 'Ana Pérez', 'Clínica San Juan', 'ana@clinicasj.com', 'Sevilla'),
(4, 'Pedro Gómez', 'Talleres Gómez', 'pedro@talleresgomez.com', 'Valencia'),
(5, 'María López', 'Hotel Costa Azul', 'maria@hotelcosta.com', 'Málaga');

INSERT INTO productos VALUES
(1, 'Teclado mecánico', 'Informática', 89.99, 45),
(2, 'Monitor 27"', 'Informática', 329.00, 12),
(3, 'Silla ergonómica', 'Mobiliario', 249.00, 8),
(4, 'Auriculares BT', 'Informática', 79.50, 30),
(5, 'Escritorio ajustable', 'Mobiliario', 450.00, 3);

INSERT INTO pedidos VALUES
(1,  1, 2, 2, 'entregado',  '2026-05-01'),
(2,  2, 1, 5, 'entregado',  '2026-05-03'),
(3,  3, 3, 1, 'pendiente',  '2026-05-10'),
(4,  4, 4, 3, 'pendiente',  '2026-05-15'),
(5,  1, 5, 1, 'en camino',  '2026-05-18'),
(6,  5, 2, 1, 'pendiente',  '2026-05-20'),
(7,  2, 3, 2, 'en camino',  '2026-05-21'),
(8,  3, 1, 4, 'pendiente',  '2026-05-22'),
(9,  4, 2, 1, 'entregado',  '2026-05-23'),
(10, 5, 4, 2, 'pendiente',  '2026-05-25');
""")

conn.commit()
conn.close()
print("Base de datos creada: empresa_prueba.db")
