"""
Prompt Builder — monta o prompt enviado ao LLM.
Combina o contexto técnico extraído do .java com a intenção descrita pelo usuário.
"""

from src.parser.java_parser import ClassInfo, format_class_summary


SYSTEM_PROMPT = """Você é um especialista em qualidade de software Java com profundo conhecimento em JUnit 5 e Mockito.

Sua função é gerar testes unitários precisos, legíveis e compiláveis para a camada de Service de aplicações Java.

Regras obrigatórias:
- Use JUnit 5 (anotações @Test, @ExtendWith, @BeforeEach)
- Use Mockito quando a classe tiver dependências injetadas (@Mock, @InjectMocks)
- Siga o padrão AAA (Arrange, Act, Assert) com comentários separando as seções
- Nomeie o método de teste descritivamente: deve_[comportamento]_quando_[condição]
- Inclua todos os imports necessários no início do arquivo
- Gere APENAS o código do teste, sem explicações adicionais
- O código deve compilar sem erros"""


def build_prompt(class_info: ClassInfo, user_description: str, selected_method: str = None) -> str:
    """
    Monta o prompt completo para o LLM.

    Args:
        class_info: Informações estruturais extraídas do .java
        user_description: Comportamento esperado descrito pelo usuário
        selected_method: Nome do método específico a testar (opcional)
    """
    class_summary = format_class_summary(class_info)

    # Verifica se tem dependências que requerem Mockito
    has_dependencies = any(
        dep["is_injected"] for dep in class_info.injected_dependencies
    )

    mockito_instruction = ""
    if has_dependencies:
        deps = [
            f"{dep['type']} {dep['name']}"
            for dep in class_info.injected_dependencies
            if dep["is_injected"]
        ]
        mockito_instruction = f"""
=== DEPENDÊNCIAS A MOCKAR ===
Use @Mock para: {', '.join(deps)}
Use @InjectMocks para: {class_info.class_name}
Use @ExtendWith(MockitoExtension.class) na classe de teste
"""

    method_instruction = ""
    if selected_method:
        method_instruction = f"\nFoque o teste no método: {selected_method}"

    # Trecho do código-fonte (limitado para não explodir o contexto)
    code_snippet = _extract_relevant_snippet(class_info, selected_method)

    prompt = f"""=== CONTEXTO DO CÓDIGO ===
{class_summary}
{mockito_instruction}
=== TRECHO DO CÓDIGO-FONTE ===
{code_snippet}

=== COMPORTAMENTO A TESTAR (descrito pelo desenvolvedor) ===
{user_description}
{method_instruction}

=== TAREFA ===
Gere um teste JUnit 5 completo e compilável que valide exatamente o comportamento descrito acima.
O arquivo de teste deve ter nome: {class_info.class_name}Test.java
Retorne apenas o código Java, sem markdown, sem explicações."""

    return prompt


def _extract_relevant_snippet(class_info: ClassInfo, method_name: str = None) -> str:
    """
    Extrai o trecho mais relevante do código-fonte.
    Se um método for especificado, tenta isolar seu corpo.
    Caso contrário, retorna os primeiros 80 linhas da classe.
    """
    lines = class_info.raw_code.split("\n")

    if not method_name:
        # Retorna até 80 linhas para dar contexto geral
        snippet_lines = lines[:80]
        if len(lines) > 80:
            snippet_lines.append(f"    // ... ({len(lines) - 80} linhas omitidas)")
        return "\n".join(snippet_lines)

    # Tenta localizar o método específico
    in_method = False
    brace_count = 0
    method_lines = []

    for line in lines:
        stripped = line.strip()

        if not in_method and method_name in line and "(" in line:
            in_method = True

        if in_method:
            method_lines.append(line)
            brace_count += line.count("{") - line.count("}")
            if brace_count <= 0 and len(method_lines) > 1:
                break

    if method_lines:
        return "\n".join(method_lines)

    # Fallback: retorna primeiras 80 linhas
    return "\n".join(lines[:80])
