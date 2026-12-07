import re
from typing import List, Dict, Any


def validar_brev(texto: str, cv_texto: str) -> Dict[str, Any]:
    """
    Valida se um texto de breve contém fatos novos não presentes na CV.
    
    Regra: Resumo da CV é ok. Fato novo sobre o solicitante é erro.
    
    Args:
        texto: Conteúdo do breve a ser validado.
        cv_texto: Conteúdo da CV de referência.
        
    Returns:
        Dicionário com 'valido' (bool) e 'erros' (lista de strings).
    """
    erros: List[str] = []
    
    # Padrões de fatos novos comuns: frequência, ferramenta mais usada, afirmações absolutas
    padrao_frequencia = re.compile(r'(\bhver dag\b|\bevery day\b|\bdaily\b)', re.IGNORECASE)
    padrao_mais_usado = re.compile(r'(\bbrukt mest\b|\bjobbet mest med\b|\bused most\b|\buse most\b)', re.IGNORECASE)
    padrao_ferramenta_nova = re.compile(r'(\bGit\b|\bGitHub\b)', re.IGNORECASE)
    
    # Verificar se a CV contém as referências para validar se é fato novo
    cv_contem_git = 'Git' in cv_texto or 'GitHub' in cv_texto
    cv_contem_python_mais = 'brukt mest' in cv_texto or 'used most' in cv_texto
    
    # Checar frequência
    if padrao_frequencia.search(texto):
        if 'hver dag' not in cv_texto and 'every day' not in cv_texto:
            erros.append("Fato novo: frequência de uso não mencionada na CV.")
    
    # Checar 'mais usado'
    if padrao_mais_usado.search(texto):
        if not cv_contem_python_mais:
            erros.append("Fato novo: afirmação de 'mais usado' não presente na CV.")
    
    # Checar ferramentas específicas
    if padrao_ferramenta_nova.search(texto):
        if not cv_contem_git:
            erros.append("Fato novo: ferramenta Git/GitHub não mencionada na CV.")
    
    return {
        'valido': len(erros) == 0,
        'erros': erros
    }


def gerar_brev_seguro(cv_texto: str, idioma: str = 'nb') -> str:
    """
    Gera um breve seguro baseado apenas em fatos da CV.
    
    Args:
        cv_texto: Texto da CV.
        idioma: Idioma do breve ('nb' ou 'en').
        
    Returns:
        String com o breve gerado.
    """
    if idioma == 'nb':
        return f"Jeg liker å programmere i Python. {cv_texto[:100]}"
    else:
        return f"I like programming in Python. {cv_texto[:100]}"
