"""
Parser de código Java usando javalang.
Extrai informações estruturais relevantes para a geração de testes de Service.
"""

import javalang
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class MethodInfo:
    name: str
    return_type: str
    parameters: List[dict]
    throws: List[str]
    is_public: bool


@dataclass
class ClassInfo:
    class_name: str
    package: str
    imports: List[str]
    injected_dependencies: List[dict]  # campos com @Autowired / @Inject / construtor
    methods: List[MethodInfo]
    raw_code: str


def parse_java_service(source_code: str) -> ClassInfo:
    """
    Recebe o código-fonte de um Service Java e retorna
    as informações estruturais necessárias para montar o prompt.
    """
    try:
        tree = javalang.parse.parse(source_code)
    except javalang.parser.JavaSyntaxError as e:
        raise ValueError(f"Erro de sintaxe no código Java: {e}")

    # Pacote
    package = tree.package.name if tree.package else ""

    # Imports
    imports = [imp.path for imp in tree.imports] if tree.imports else []

    class_name = ""
    injected_dependencies = []
    methods = []

    for _, class_decl in tree.filter(javalang.tree.ClassDeclaration):
        class_name = class_decl.name

        # Dependências injetadas: campos anotados ou declarados como interface/classe
        for field_decl in class_decl.fields:
            annotations = [a.name for a in field_decl.annotations] if field_decl.annotations else []
            is_injected = any(a in annotations for a in ["Autowired", "Inject", "Value"])

            # Mesmo sem anotação, captura campos que são interfaces (padrão de injeção por construtor)
            field_type = field_decl.type.name if hasattr(field_decl.type, 'name') else str(field_decl.type)
            for declarator in field_decl.declarators:
                injected_dependencies.append({
                    "name": declarator.name,
                    "type": field_type,
                    "annotations": annotations,
                    "is_injected": is_injected or field_type.endswith("Repository") or field_type.endswith("Service")
                })

        # Métodos públicos
        for method in class_decl.methods:
            modifiers = method.modifiers or set()
            if "public" not in modifiers:
                continue

            params = []
            for param in method.parameters:
                param_type = param.type.name if hasattr(param.type, 'name') else str(param.type)
                params.append({"name": param.name, "type": param_type})

            throws = []
            if method.throws:
                throws = [t.name if hasattr(t, 'name') else str(t) for t in method.throws]

            return_type = "void"
            if method.return_type:
                return_type = method.return_type.name if hasattr(method.return_type, 'name') else str(method.return_type)

            methods.append(MethodInfo(
                name=method.name,
                return_type=return_type,
                parameters=params,
                throws=throws,
                is_public=True
            ))

        break  # Processa apenas a primeira classe declarada

    return ClassInfo(
        class_name=class_name,
        package=package,
        imports=imports,
        injected_dependencies=injected_dependencies,
        methods=methods,
        raw_code=source_code
    )


def format_class_summary(info: ClassInfo) -> str:
    """Formata o resumo estrutural da classe para uso no prompt."""
    lines = []
    lines.append(f"Classe: {info.class_name}")
    if info.package:
        lines.append(f"Pacote: {info.package}")

    if info.injected_dependencies:
        lines.append("\nDependências injetadas (requerem Mockito):")
        for dep in info.injected_dependencies:
            if dep["is_injected"]:
                lines.append(f"  - {dep['name']}: {dep['type']}")

    if info.methods:
        lines.append("\nMétodos públicos disponíveis:")
        for m in info.methods:
            params_str = ", ".join(f"{p['type']} {p['name']}" for p in m.parameters)
            throws_str = f" throws {', '.join(m.throws)}" if m.throws else ""
            lines.append(f"  - {m.return_type} {m.name}({params_str}){throws_str}")

    return "\n".join(lines)
