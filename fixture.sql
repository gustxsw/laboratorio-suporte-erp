-- Universo inteiramente sintético. Valores em centavos para evitar arredondamento.
PRAGMA foreign_keys = ON;
CREATE TABLE pedido (
    id TEXT PRIMARY KEY,
    valor_centavos INTEGER NOT NULL CHECK(valor_centavos > 0),
    status TEXT NOT NULL CHECK(status IN ('PENDENTE','PAGO'))
);
CREATE TABLE recebimento (
    id TEXT PRIMARY KEY,
    pedido_id TEXT NOT NULL REFERENCES pedido(id),
    valor_centavos INTEGER NOT NULL CHECK(valor_centavos > 0),
    status TEXT NOT NULL CHECK(status IN ('CONFIRMADO','PENDENTE'))
);
CREATE TABLE evento (
    entrega_id INTEGER PRIMARY KEY,
    evento_id TEXT NOT NULL,
    recebimento_id TEXT NOT NULL REFERENCES recebimento(id),
    recebido_em TEXT NOT NULL
);
INSERT INTO pedido VALUES
 ('DEMO-001', 12500, 'PAGO'),
 ('DEMO-002', 9900, 'PENDENTE'),
 ('DEMO-003', 15000, 'PAGO'),
 ('DEMO-004', 3490, 'PAGO'),
 ('DEMO-005', 7000, 'PENDENTE'),
 ('DEMO-006', 20000, 'PAGO'),
 ('DEMO-007', 3000, 'PENDENTE');
INSERT INTO recebimento VALUES
 ('REC-001', 'DEMO-001',12500,'CONFIRMADO'),
 ('REC-002', 'DEMO-002',9900,'CONFIRMADO'),
 ('REC-004', 'DEMO-004',3000,'CONFIRMADO'),
 ('REC-005', 'DEMO-005',7000,'PENDENTE'),
 ('REC-006A','DEMO-006',10000,'CONFIRMADO'),
 ('REC-006B','DEMO-006',10000,'CONFIRMADO'),
 ('REC-007', 'DEMO-007',4500,'CONFIRMADO');
INSERT INTO evento VALUES
 (1,'EV-001','REC-001','2030-01-01T10:00:00Z'),
 (2,'EV-002','REC-002','2030-01-01T10:02:01Z'),
 (3,'EV-002','REC-002','2030-01-01T10:02:02Z'),
 (4,'EV-004','REC-004','2030-01-01T10:04:00Z'),
 (5,'EV-006A','REC-006A','2030-01-01T10:06:00Z'),
 (6,'EV-006B','REC-006B','2030-01-01T10:06:01Z'),
 (7,'EV-007','REC-007','2030-01-01T10:07:00Z');
