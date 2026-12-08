# Exemplos

```python
from f1.config.configuracao import Configuracao
from f1.infra.cliente_openf1 import ClienteOpenF1
from f1.ingestao.sessoes import listar_sessoes
from f1.ingestao.voltas import carregar_sessoes
from f1.transformacao.ranking import top_n_por_circuito

cliente = ClienteOpenF1(Configuracao())
sessoes = listar_sessoes(cliente, [2024])
voltas, pilotos = carregar_sessoes(cliente, sessoes[:1])
top = top_n_por_circuito(voltas, {s.session_key: s for s in sessoes}, pilotos)
```