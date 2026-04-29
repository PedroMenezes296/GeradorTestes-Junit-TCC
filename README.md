# TestGen 🧪
> Gerador de testes JUnit para camada Service com Inteligência Artificial

Trabalho de Conclusão de Curso — Pedro Baranano Menezes  
Universidade Federal do Pampa (UNIPAMPA) — Engenharia de Software

---

## Sobre o projeto

TestGen é uma ferramenta web que auxilia desenvolvedores Java a gerar testes unitários automatizados para a camada de **Service**, combinando análise estática de código com um modelo de linguagem (LLM).

O desenvolvedor informa dois elementos:

1. O código-fonte da classe Service (`.java`)
2. Uma descrição em linguagem natural do comportamento que deseja validar

A ferramenta analisa a estrutura do código, identifica dependências que precisam de Mockito, monta um prompt contextualizado e envia ao Claude (Anthropic), devolvendo um teste JUnit 5 pronto para uso.

---

## Problema que resolve

Em projetos Java com regras de negócio complexas, uma das maiores dificuldades práticas é transformar requisitos funcionais descritos em linguagem natural em testes automatizados claros e bem estruturados. Quando essa transformação falha, falhas só são detectadas em fases tardias do desenvolvimento — aumentando o custo de correção e o retrabalho.

---

## Stack tecnológico

| Camada | Tecnologia | Motivo da escolha |
|---|---|---|
| Backend | Python 3.11+ | Melhor ecossistema para integração com LLMs |
| Servidor web | Flask | Leve, simples, adequado para protótipo acadêmico |
| Parser Java | javalang | Análise AST de código Java em Python puro |
| LLM | Claude Sonnet (Anthropic) | Melhor custo-benefício para geração de código |
| Frontend | HTML + CSS + JS vanilla | Sem dependências externas, fácil de manter |

---

## Arquitetura — Fase 1

```
Usuário
  │
  ├── Cola código .java ──────────────┐
  └── Descreve comportamento esperado ┘
                                      │
                              [Parser AST]
                              javalang extrai:
                              - Nome da classe
                              - Métodos públicos
                              - Dependências injetadas
                                      │
                            [Prompt Builder]
                            Monta contexto técnico
                            + intenção do usuário
                                      │
                              [LLM — Claude]
                              API Anthropic
                                      │
                            [Teste JUnit gerado]
                            Exibido na interface
                            pronto para copiar
```

---

## Estrutura do projeto

```
tcc-test-generator/
├── app.py                         # Servidor Flask + rotas + interface HTML
├── requirements.txt               # Dependências Python
├── README.md
├── examples/
│   └── PagamentoService.java      # Service de exemplo para testes
└── src/
    ├── parser/
    │   └── java_parser.py         # Parser AST — extrai estrutura do .java
    ├── prompt/
    │   └── prompt_builder.py      # Monta o prompt contextualizado para o LLM
    ├── llm/
    │   └── client.py              # Wrapper da API Anthropic
    └── validator/                 # Fase 2 — validação com javac (em breve)
```

---

## Como rodar

### Pré-requisitos

- Python 3.11 ou superior
- pip
- Conta na [Anthropic](https://console.anthropic.com) para obter uma API Key

### Instalação

```bash
# 1. Clone o repositório
  #SSH
    git clone git@github.com:PedroMenezes296/GeradorTestes-Junit-TCC.git
  #HTTP
    git clone https://github.com/PedroMenezes296/GeradorTestes-Junit-TCC.git
cd tcc-test-generator

# 2. Instale as dependências
pip install -r requirements.txt

# 3. (Opcional) Configure a API Key como variável de ambiente
export ANTHROPIC_API_KEY="sk-ant-..."

# 4. Inicie o servidor
python app.py
```

### Uso

Acesse `http://localhost:5000` no navegador.

1. Informe sua API Key da Anthropic no campo indicado
2. Cole o código da sua classe Service no campo da esquerda
3. A ferramenta detecta automaticamente os métodos e dependências
4. Selecione o método que deseja testar (opcional)
5. Descreva em linguagem natural o comportamento esperado
6. Clique em **Gerar Teste JUnit**
7. Copie o teste gerado e adicione ao seu projeto

### Exemplo de uso

**Entrada — código Java:**
```java
@Service
public class PagamentoService {

    @Autowired
    private PagamentoRepository pagamentoRepository;

    public boolean processar(Pagamento pagamento) {
        if (pagamento.getValor() <= 0) return false;
        return pagamentoRepository.save(pagamento) != null;
    }
}
```

**Entrada — descrição do comportamento:**
```
deve retornar false quando o valor do pagamento for zero ou negativo
```

**Saída gerada:**
```java
@ExtendWith(MockitoExtension.class)
class PagamentoServiceTest {

    @Mock
    private PagamentoRepository pagamentoRepository;

    @InjectMocks
    private PagamentoService pagamentoService;

    @Test
    void deve_retornarFalse_quando_valorForZeroOuNegativo() {
        // Arrange
        Pagamento pagamento = new Pagamento();
        pagamento.setValor(-10.0);

        // Act
        boolean resultado = pagamentoService.processar(pagamento);

        // Assert
        assertFalse(resultado);
        verifyNoInteractions(pagamentoRepository);
    }
}
```

---

## Fases do projeto

- [x] **Fase 1** — Pipeline básico: parser + prompt + LLM + interface web
- [ ] **Fase 2** — Validação com `javac`: loop de re-prompt em caso de erro de compilação (até 3 tentativas)
- [ ] **Fase 3** — Detecção automática de necessidade de Mockito por tipo de dependência
- [ ] **Fase 4** — Avaliação de qualidade: cobertura com JaCoCo, comparação com testes manuais

---

## Decisões de design

**Por que Python e não Java?**  
A ferramenta *gera* código Java, mas não *é* Java. Python oferece integração nativa com SDKs de LLM, bibliotecas de NLP e prototipagem rápida — vantagens significativas para um projeto de pesquisa.

**Por que não é uma API REST?**  
A ferramenta expõe endpoints HTTP que recebem e devolvem JSON, mas segue o modelo RPC (chamada remota de procedimento) — ações, não recursos. Chamar de REST seria tecnicamente impreciso.

**Por que a API Key fica com o usuário?**  
O modelo correto para uma ferramenta acadêmica é que cada usuário use sua própria chave. Isso evita custos centralizados, mantém a privacidade e reflete como ferramentas profissionais reais funcionam.

---

## Referências

KANG, Sungmin et al. Explainable automated debugging via large language model-driven scientific debugging. *Empirical Software Engineering*, v. 30, 2025.

MODI, Rohan et al. DebugMate: an AI agent for efficient on-call debugging in complex production systems. *Discover Data*, v. 3, 2025.

---

## Licença

Projeto acadêmico — UNIPAMPA 2025. Todos os direitos reservados ao autor.
