# Laboratório de suporte ERP

Demonstração educacional de uma investigação de divergências entre pedidos, recebimentos e eventos de integração. O objetivo é ter uma evidência técnica antes de encaminhar um incidente, sem alterar os registros do sistema.

> Laboratório novo, preparado com auxílio de IA para estudo e revisão. Não é código de produção, não representa dados ou integrações de clientes e não comprova domínio autônomo de programação.

## Cenário

O caixa exibe um pedido pendente, mas há confirmação de recebimento. Um evento de integração chegou duas vezes. Como separar os fatos e chegar a uma hipótese sem confundir a repetição do evento com uma cobrança duplicada?

```mermaid
flowchart LR
    P[Pedido ERP] --> R[Registro de recebimento]
    R --> E[Entregas de eventos]
    P & R & E --> Q[Consulta SQL somente leitura]
    Q --> A[Achados com evidências]
```

A consulta agrega recebimentos confirmados antes de avaliar entregas de eventos. Um evento pode ser reenviado sem que exista outro recebimento. Os valores monetários são representados em centavos inteiros.

## Executar localmente

Requer Python 3.10+ e sua biblioteca padrão. Não é necessário instalar dependências nem criar conta em serviços externos.

```bash
python lab.py init
python lab.py diagnose
python lab.py diagnose --json
python -m unittest -v
```

A opção global `--db caminho.sqlite` deve ser informada antes de `init` ou `diagnose`. A inicialização não sobrescreve arquivos existentes. O diagnóstico abre a base com modo de leitura e não faz atualizações.

### Saída esperada

```text
Achados: 5
ALTA  | DEMO-002 | STATUS_DESATUALIZADO | status=PENDENTE; confirmado=9900 centavos
MEDIA | DEMO-002 | EVENTO_REENTREGUE | evento=EV-002; entregas=2
ALTA  | DEMO-003 | PAGO_SEM_CONFIRMACAO | esperado=15000 centavos; confirmado=0
ALTA  | DEMO-004 | VALOR_DIVERGENTE | esperado=3490 centavos; confirmado=3000
ALTA  | DEMO-007 | VALOR_DIVERGENTE | esperado=3000 centavos; confirmado=4500
```

## Como usar em uma triagem simulada

| Achado | Ação a investigar |
|---|---|
| Status desatualizado | Conferir processamento e persistência do evento antes de encaminhar ao desenvolvimento. |
| Evento reentregue | Correlacionar ID e registros; confirmar se a rotina é idempotente e se houve efeito duplicado. |
| Pago sem confirmação | Conferir origem do status e histórico do recebimento; não reprocessar automaticamente. |
| Valor divergente | Conferir pagamento parcial, ajuste ou duplicidade antes de classificar o incidente. |

Exemplo de mensagem de escalonamento (fictícia): “O pedido DEMO-002 consta pendente no ERP. Existe recebimento confirmado de R$ 99,00, correspondente ao total do pedido; o evento EV-002 possui duas entregas. Sugiro verificar a atualização do status e a idempotência da rotina. Não identifiquei cobrança duplicada apenas por essa evidência.”

## Estrutura

- `fixture.sql`: esquema e dados sintéticos, incluindo casos normais e divergentes.
- `diagnostico.sql`: consulta de conciliação, separando valores de entregas.
- `lab.py`: criação da base e diagnóstico CLI, com saída JSON para análise.
- `test_lab.py`: testes automatizados de divergências, reentregas, proteção do banco e saída real do CLI.

## Limites

O modelo não considera estornos, chargebacks, descontos, múltiplas moedas, atrasos aceitáveis, recebimentos fora da base ou contratos de provedores. Não consulta bancos reais nem realiza cobrança, retransmissão ou correção automática. Os resultados são hipóteses baseadas exclusivamente nos registros sintéticos, não prova de erro de um fornecedor. As etiquetas de severidade são ilustrativas para fins de triagem.
