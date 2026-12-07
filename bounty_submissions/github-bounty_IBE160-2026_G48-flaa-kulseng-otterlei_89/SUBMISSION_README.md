# Submissão: Validação de Breves (Issue #89)

## O que foi implementado

Implementação em Python para validar se textos de breves contêm fatos novos não presentes na CV do solicitante.

### Funcionalidades

1. **`validar_brev(texto, cv_texto)`**: Valida um breve contra a CV, identificando fatos novos como:
   - Afirmações de frequência ("hver dag", "every day")
   - Afirmações de "mais usado" ("brukt mest", "used most")
   - Ferramentas não mencionadas na CV (Git, GitHub)

2. **`gerar_brev_seguro(cv_texto, idioma)`**: Gera um breve seguro baseado apenas em fatos da CV.

## Como rodar os testes

```bash
# Instalar dependências
pip install pytest

# Rodar testes
pytest test_solution.py -v
```

## Como submeter o PR

1. Clone o repositório
2. Crie uma branch: `git checkout -b fix/brev-validacao-89`
3. Adicione os arquivos `solution.py` e `test_solution.py`
4. Rode os testes para garantir que passam
5. Crie o PR para a branch principal

## Regras aplicadas

- Resumo da CV é permitido
- Fato novo sobre o solicitante é erro
- Validação cobre casos em norueguês e inglês
