# Golden Raspberry Awards – API (Pior Filme)

API REST em FastAPI para leitura dos indicados e vencedores da categoria **Pior Filme** do Golden Raspberry Awards.

## Requisitos

- Python 3.11+
- O ficheiro `Movielist.csv` na raiz do projeto

## Instalação

```bash
pip install -r requirements.txt
```

## Executar a aplicação

Na raiz do projeto:

```bash
uvicorn app.main:app --reload
```

A API fica disponível em: http://127.0.0.1:8000

- Documentação interativa (Swagger): http://127.0.0.1:8000/docs  
- Health check: http://127.0.0.1:8000/health  
- Intervalos de produtores: http://127.0.0.1:8000/api/producers/intervals  

## Executar os testes de integração

```bash
pytest tests/ -v
```

Os testes garantem que os dados devolvidos pela API estão de acordo com o CSV (estrutura da resposta e valores esperados, ex.: Joel Silver com intervalo mínimo 1 entre 1990 e 1991).

## Comportamento

- Ao iniciar, a aplicação lê o `Movielist.csv` e carrega os dados numa base SQLite em memória (sem instalação externa).
- **GET /api/producers/intervals** devolve:
  - **min**: produtores com menor intervalo entre dois prémios consecutivos;
  - **max**: produtores com maior intervalo entre dois prémios consecutivos.

Formato da resposta (conforme especificação):

```json
{
  "min": [
    {
      "producer": "Joel Silver",
      "interval": 1,
      "previousWin": 1990,
      "followingWin": 1991
    }
  ],
  "max": [
    {
      "producer": "Matthew Vaughn",
      "interval": 13,
      "previousWin": 2002,
      "followingWin": 2015
    }
  ]
}
```

## Estrutura do projeto

```
.
├── app/
│   ├── main.py       # FastAPI app e endpoints
│   ├── database.py   # SQLite em memória
│   ├── models.py     # Modelos SQLAlchemy
│   ├── schemas.py    # Schemas Pydantic
│   ├── services.py   # Lógica de intervalos min/max
│   └── csv_loader.py # Carregamento do CSV na DB
├── tests/
│   ├── conftest.py
│   └── test_integration.py
├── Movielist.csv
├── requirements.txt
└── README.md
```
