# --- Motor simples de recomendação com Lógica Proposicional + Frames ---

from typing import Dict, Set, List, Tuple

# --- Frames: Filmes ---
filmes = {
    "f1": {
        "titulo": "Operação Relâmpago",
        "generos": {"Acao"},
        "ano": 2025,
        "nota": 8.1,
        "classificacao": 14,
        "tags": {"herói", "perseguição"}
    },
    "f2": {
        "titulo": "Risos em Família",
        "generos": {"Comedia"},
        "ano": 2023,
        "nota": 7.6,
        "classificacao": 12,
        "tags": {"família", "leve"}
    },
    "f3": {
        "titulo": "Noite Sombria",
        "generos": {"Terror"},
        "ano": 2021,
        "nota": 7.2,
        "classificacao": 16,
        "tags": {"suspense"}
    }
}

# --- Frames: Usuários ---
usuarios = {
    "u1": {
        "preferencias_genero": {"Acao"},
        "evitar_conteudo": {"TerrorPesado"},
        "limite_idade": 14,
        "preferencia_recencia": True,
        "limite_minimo_nota": 7.5
    },
    "u2": {
        "preferencias_genero": {"Comedia"},
        "evitar_conteudo": set(),
        "limite_idade": 16,
        "preferencia_recencia": False,
        "limite_minimo_nota": 7.0
    },
    "u3": {
        "preferencias_genero": {"Terror"},
        "evitar_conteudo": set(),
        "limite_idade": 18,
        "preferencia_recencia": False,
        "limite_minimo_nota": 7.0
    }
}

CURRENT_YEAR = 2025

# --- Extração de proposições a partir dos frames ---
def extrair_proposicoes_filme(f_id: str, f: Dict) -> Set[str]:
    props = set()
    if "Acao" in f["generos"]:
        props.add(f"Acao({f_id})")
    if "Comedia" in f["generos"]:
        props.add(f"Comedia({f_id})")
    if "Terror" in f["generos"]:
        props.add(f"Terror({f_id})")
    if f["nota"] >= 7.5:
        props.add(f"AltaClassificacao({f_id})")
    if CURRENT_YEAR - f["ano"] <= 2:
        props.add(f"LancamentoRecente({f_id})")
    return props

def extrair_proposicoes_usuario(u_id: str, u: Dict) -> Set[str]:
    props = set()
    for g in u["preferencias_genero"]:
        if g == "Acao":
            props.add(f"GostaAcao({u_id})")
        if g == "Comedia":
            props.add(f"GostaComedia({u_id})")
        if g == "Terror":
            props.add(f"GostaTerror({u_id})")
    if "TerrorPesado" in u.get("evitar_conteudo", set()):
        props.add(f"SemConteudoSensivel({u_id})")
    if u.get("preferencia_recencia", False):
        props.add(f"PrefereRecencia({u_id})")
    return props

# --- Verificação de elegibilidade e sugestão ---
def checa_elegibilidade(u_id: str, f_id: str, f_props: Set[str], u_props: Set[str], usuario: Dict, filme: Dict) -> Tuple[bool, List[str]]:
    reasons = []
    if filme["classificacao"] > usuario["limite_idade"]:
        reasons.append(f"Bloqueado por limite de idade: {filme['classificacao']} > {usuario['limite_idade']}")
        return False, reasons
    if f"Terror({f_id})" in f_props and f"SemConteudoSensivel({u_id})" in u_props:
        reasons.append("Regra R7: Usuário evita terror -> não elegível")
        return False, reasons
    if f"Acao({f_id})" in f_props and f"GostaAcao({u_id})" in u_props:
        reasons.append("Regra R1: gosta de Ação -> Elegível")
        return True, reasons
    if f"Comedia({f_id})" in f_props and f"GostaComedia({u_id})" in u_props:
        reasons.append("Regra R2: gosta de Comédia -> Elegível")
        return True, reasons
    if f"Terror({f_id})" in f_props and f"GostaTerror({u_id})" in u_props and f"SemConteudoSensivel({u_id})" not in u_props:
        reasons.append("Regra R3: gosta de Terror e não evita -> Elegível")
        return True, reasons
    reasons.append("Nenhuma regra acionada -> não elegível")
    return False, reasons

def decidir_sugerir(elegivel: bool, f_props: Set[str], usuario: Dict, justificativas: List[str]) -> Tuple[bool, List[str]]:
    steps = []
    if not elegivel:
        steps.append("Não elegível => não sugerir")
        return False, steps + justificativas
    if any(p.startswith("AltaClassificacao") for p in f_props):
        steps.append("R4: Alta classificação => sugerir")
        return True, steps + justificativas
    if any(p.startswith("LancamentoRecente") for p in f_props):
        steps.append("R5: Lançamento recente => sugerir")
        return True, steps + justificativas
    steps.append("R6: elegível mas sem nota alta/recência => não sugerir")
    return False, steps + justificativas

# --- Motor de recomendação ---
def recomendar_todas(usuario_base: Dict[str, Dict], filmes_base: Dict[str, Dict]):
    resultados = []
    for u_id, u in usuario_base.items():
        for f_id, f in filmes_base.items():
            f_props = extrair_proposicoes_filme(f_id, f)
            u_props = extrair_proposicoes_usuario(u_id, u)
            eleg, just = checa_elegibilidade(u_id, f_id, f_props, u_props, u, f)
            sugerir, just_sugerir = decidir_sugerir(eleg, f_props, u, just)
            resultados.append({
                "usuario": u_id,
                "filme": f["titulo"],
                "elegivel": eleg,
                "sugerir": sugerir,
                "justificativas": just_sugerir
            })
    return resultados

# --- Teste ---
if __name__ == "__main__":
    recs = recomendar_todas(usuarios, filmes)
    for r in recs:
        print(f"Usuário {r['usuario']} -> Filme: {r['filme']}")
        print("  Elegível:", r["elegivel"], "| Sugerir:", r["sugerir"])
        print("  Justificativas:")
        for j in r["justificativas"]:
            print("   -", j)
        print("-" * 50)
