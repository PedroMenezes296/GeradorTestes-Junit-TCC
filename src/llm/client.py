"""
Cliente LLM — chama a API da Anthropic e retorna o teste gerado.
"""

import anthropic
import re


def generate_test(system_prompt: str, user_prompt: str, api_key: str) -> dict:
    """
    Envia o prompt ao Claude e retorna o teste gerado.

    Returns:
        dict com 'code' (código gerado), 'success' (bool) e 'error' (mensagem se falhar)
    """
    try:
        client = anthropic.Anthropic(api_key=api_key)

        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            system=system_prompt
        )

        raw_text = message.content[0].text

        # Remove blocos markdown caso o modelo os inclua mesmo com instrução contrária
        code = _clean_code_output(raw_text)

        return {
            "success": True,
            "code": code,
            "raw": raw_text,
            "input_tokens": message.usage.input_tokens,
            "output_tokens": message.usage.output_tokens
        }

    except anthropic.AuthenticationError:
        return {"success": False, "error": "API Key inválida. Verifique sua chave da Anthropic."}
    except anthropic.RateLimitError:
        return {"success": False, "error": "Limite de requisições atingido. Tente novamente em alguns segundos."}
    except Exception as e:
        return {"success": False, "error": f"Erro ao chamar a API: {str(e)}"}


def _clean_code_output(text: str) -> str:
    """Remove blocos de markdown do output do LLM."""
    # Remove ```java ... ``` ou ``` ... ```
    text = re.sub(r"```(?:java)?\n?", "", text)
    text = re.sub(r"```", "", text)
    return text.strip()
