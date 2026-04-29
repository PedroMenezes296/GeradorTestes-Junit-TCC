# TestGen — Gerador de Testes JUnit com IA
**TCC — Pedro Baranano Menezes | UNIPAMPA**

Ferramenta web que combina análise estática de código Java com LLM (Claude)
para gerar testes JUnit 5 para a camada de Service.

---

## Fase 1 — O que está implementado

- Parser AST do código Java via `javalang`
- Extração automática de: nome da classe, métodos públicos, dependências injetadas
- Seleção do método a testar via interface
- Montagem de prompt contextualizado (código + intenção do usuário)
- Chamada à API do Claude (claude-sonnet-4-5)
- Exibição do teste gerado com opção de cópia

---

## Como rodar

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Configurar API Key (opcional — pode informar na interface)
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Rodar o servidor
```bash
python app.py
```

### 4. Abrir no navegador
```
http://localhost:5000
```

---

## Estrutura do projeto

```
tcc-test-generator/
├── app.py                        # Servidor Flask + rotas + HTML da interface
├── requirements.txt
├── examples/
│   └── PagamentoService.java     # Exemplo de Service para testar
└── src/
    ├── parser/
    │   └── java_parser.py        # Parser AST — extrai estrutura do .java
    ├── prompt/
    │   └── prompt_builder.py     # Monta o prompt para o LLM
    ├── llm/
    │   └── client.py             # Chamada à API Anthropic
    └── validator/                # Fase 2 — compilação com javac (em breve)
```

---

## Próximas fases

- **Fase 2** — Loop de validação: compila com `javac`, reenvia erro ao LLM (até 3x)
- **Fase 3** — Detecção automática de Mockito por tipo de dependência
- **Fase 4** — Avaliação com JaCoCo: cobertura dos testes gerados vs manuais
