-- Primeiro agrega recebimentos, depois analisa as entregas de eventos.
-- Não unir diretamente evento x recebimento para somar valores:
-- novas tentativas de entrega multiplicariam as somas.
WITH totais AS (
    SELECT p.id, p.status, p.valor_centavos AS esperado,
           COALESCE(SUM(CASE WHEN r.status='CONFIRMADO'
                             THEN r.valor_centavos ELSE 0 END),0) AS confirmado
    FROM pedido p LEFT JOIN recebimento r ON r.pedido_id=p.id
    GROUP BY p.id, p.status, p.valor_centavos
), duplicados AS (
    SELECT r.pedido_id, e.evento_id, COUNT(*) AS entregas
    FROM evento e JOIN recebimento r ON r.id=e.recebimento_id
    GROUP BY r.pedido_id, e.evento_id
    HAVING COUNT(*) > 1
), achados AS (
    SELECT 'ALTA' AS severidade, id AS pedido, 'PAGO_SEM_CONFIRMACAO' AS codigo,
           printf('esperado=%d centavos; confirmado=0',esperado) AS evidencia
    FROM totais WHERE status='PAGO' AND confirmado=0
    UNION ALL
    SELECT 'ALTA', id, 'VALOR_DIVERGENTE',
           printf('esperado=%d centavos; confirmado=%d',esperado,confirmado)
    FROM totais WHERE confirmado>0 AND confirmado<>esperado
    UNION ALL
    SELECT 'ALTA', id, 'STATUS_DESATUALIZADO',
           printf('status=PENDENTE; confirmado=%d centavos',confirmado)
    FROM totais WHERE status='PENDENTE' AND confirmado=esperado
    UNION ALL
    SELECT 'MEDIA', pedido_id, 'EVENTO_REENTREGUE',
           printf('evento=%s; entregas=%d',evento_id,entregas)
    FROM duplicados
)
SELECT severidade,pedido,codigo,evidencia
FROM achados ORDER BY pedido,severidade,codigo;
