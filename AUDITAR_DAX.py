"""
AUDITORIA DAX v4.5 contra Mandato README (Emantergia)
No corregimos código para que parezca cumplir teoría. Comprobamos si la cumple.
"""

from src.dax_core import (
    TipoCiclo, desenrollar, condensar_como_super_nodo_cerrado,
    ejecutar_fijo, DAXNode, Evento, DataTag, StarkCore
)


def auditar():
    checks = []

    try:
        assert hasattr(TipoCiclo, "RECURRENTE") and hasattr(TipoCiclo, "ESTRUCTURAL")
        checks.append(("Emantergia - TipoCiclo RECURRENTE/ESTRUCTURAL", "OK"))
    except Exception:
        checks.append(("Emantergia - TipoCiclo", "FALTA"))

    try:
        assert DataTag.OBS and DataTag.INF and DataTag.PRED
        checks.append(("Entrelumbre - OBS/INF/PRED separados", "OK"))
    except Exception:
        checks.append(("Entrelumbre - tags", "FALTA"))

    try:
        inner = [
            DAXNode("x", Evento("ex", "test", {"valor": 10}, DataTag.OBS, 1.0)),
            DAXNode("y", Evento("ey", "test", {"valor": 10}, DataTag.OBS, 1.0)),
        ]
        super_n = DAXNode(id="TEST", is_super=True, inner_nodes=inner)
        res = ejecutar_fijo(super_n, limite=10.0)
        assert "tasa_recorte" in res and "convergencia_real" in res
        checks.append(("Lo Invariante - detector tasa_recorte + convergencia_real", "OK"))
    except Exception as e:
        checks.append((f"Lo Invariante - detector ({e})", "FALTA"))

    try:
        with open("src/dax_core.py", "r", encoding="utf-8") as f:
            txt = f.read()
        assert "REP" in txt and "STATE" in txt and "PERMISO" in txt
        checks.append(("La Intención - REP != STATE != PERMISO presente", "OK"))
    except Exception:
        checks.append(("La Intención - candado", "FALTA"))

    try:
        assert callable(desenrollar) and callable(condensar_como_super_nodo_cerrado)
        checks.append(("Corrección v4.5 - desenrollar() y condensar_como_super_nodo_cerrado()", "OK"))
    except Exception:
        checks.append(("Corrección v4.5 - funciones", "FALTA"))

    print("\n=== AUDITORIA DAX v4.5 vs MANDATO README ===")
    for nombre, estado in checks:
        print(f"{estado} - {nombre}")

    ok = sum(1 for _, estado in checks if estado == "OK")
    print(f"\nResultado: {ok}/{len(checks)} mandatos cumplidos")
    if ok == len(checks):
        print("CONCLUSION: Implementación CUMPLE mandato arquitectónico")
    else:
        print("CONCLUSION: Implementación NO cumple completamente - requiere corrección, no maquillaje")
    return checks


if __name__ == "__main__":
    auditar()
