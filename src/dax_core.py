"""
STARKCORE DAX - SISTEMA UNIFICADO
Emantergia + Entrelumbre + Lo Invariante + La Intención
Autor: Luis Burciaga Miker - Ensenada
v4.5 - No es un motor más rápido. Es un motor que no miente.

1. EMANTERGIA: la precedencia es representación; la recurrencia es real.
2. ENTRELUMBRE: persistencia no es identidad; el clipping puede falsear estabilidad.
3. LO INVARIANTE: si tasa_recorte > 0.5 y convergencia = True, hay persistencia falsa.
4. LA INTENCIÓN: REP != STATE != PERMISO. Leer no es autorizar.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional
from enum import Enum
from collections import defaultdict, deque


class DataTag(Enum):
    OBS = "OBS"
    INF = "INF"
    PRED = "PRED"


class TipoCiclo(Enum):
    RECURRENTE = "recurrente"
    ESTRUCTURAL = "estructural"


@dataclass
class Evento:
    id: str
    tipo: str
    payload: dict
    tag: DataTag
    conf: float
    vector_clock: Dict[str, int] = field(default_factory=dict)
    intencional: bool = False

    def vc_concurrente(self, other: "Evento") -> bool:
        if not self.vector_clock or not other.vector_clock:
            return True
        all_keys = set(self.vector_clock) | set(other.vector_clock)
        less = False
        greater = False
        for k in all_keys:
            a = self.vector_clock.get(k, 0)
            b = other.vector_clock.get(k, 0)
            if a < b:
                less = True
            if a > b:
                greater = True
        return less and greater


@dataclass
class DAXNode:
    id: str
    evento: Optional[Evento] = None
    deps: Set[str] = field(default_factory=set)
    is_super: bool = False
    inner_nodes: List["DAXNode"] = field(default_factory=list)
    cerrado: bool = False

    @property
    def conf(self) -> float:
        if self.evento:
            return self.evento.conf
        if self.inner_nodes:
            return min(n.conf for n in self.inner_nodes)
        return 1.0


def ciclo_es_OBS_puro(ciclo: List[str], nodes: Dict[str, DAXNode]) -> bool:
    return all(nodes[n].evento and nodes[n].evento.tag == DataTag.OBS for n in ciclo)


def ciclo_es_intencional(ciclo: List[str], nodes: Dict[str, DAXNode]) -> bool:
    return any(nodes[n].evento and nodes[n].evento.intencional for n in ciclo)


def desenrollar(ciclo: List[str], nodes: Dict[str, DAXNode], vueltas=3) -> List[str]:
    """Despliega un ciclo recurrente con subíndices, preservando el cierre como historial."""
    print(f"  [Emantergia] Desenrollando ciclo recurrente {ciclo} -> {vueltas} vueltas")
    desenrollado = []
    for i in range(1, vueltas + 1):
        for nid in ciclo:
            nuevo_id = f"{nid}_{i}"
            orig = nodes[nid]
            clon = DAXNode(id=nuevo_id, evento=orig.evento, deps=set())
            if i > 1 or ciclo.index(nid) > 0:
                prev_idx = len(desenrollado) - 1
                if prev_idx >= 0:
                    clon.deps.add(desenrollado[prev_idx])
            nodes[nuevo_id] = clon
            desenrollado.append(nuevo_id)
    for nid in ciclo:
        if nid in nodes:
            del nodes[nid]
    return desenrollado


def condensar_como_super_nodo_cerrado(ciclo: List[str], nodes: Dict[str, DAXNode]) -> str:
    """Condensa un ciclo estructural conservando sus nodos internos y el cierre."""
    print(f"  [Emantergia] Condensando ciclo estructural {ciclo} como anillo cerrado")
    super_id = f"ANILLO_{'_'.join(ciclo)}"
    inner = [nodes[n] for n in ciclo]
    ext = set()
    for n in ciclo:
        for d in nodes[n].deps:
            if d not in ciclo:
                ext.add(d)
    for n in ciclo:
        del nodes[n]
    for nid, node in nodes.items():
        if node.deps & set(ciclo):
            node.deps = (node.deps - set(ciclo)) | {super_id}
    super_node = DAXNode(
        id=super_id, is_super=True, inner_nodes=inner, deps=ext, cerrado=True
    )
    nodes[super_id] = super_node
    return super_id


def valor_toco_limite(valor: float, limite=10.0) -> bool:
    return abs(valor) >= limite * 0.99


def ejecutar_fijo(super_nodo: DAXNode, limite=10.0, max_iter=8, tol=1e-3):
    """Evalúa el punto fijo y reporta la tasa de valores próximos al límite."""
    print(f"  [Entrelumbre] Ejecutando fijo para {super_nodo.id} cerrado={super_nodo.cerrado}")
    recortados = 0
    total = 0
    prev = {
        n.id: n.evento.payload.get("valor", 0) if n.evento else 0
        for n in super_nodo.inner_nodes
    }

    for it in range(max_iter):
        for node in super_nodo.inner_nodes:
            if not node.evento:
                continue
            total += 1
            v = node.evento.payload.get("valor", 0)
            if valor_toco_limite(v, limite):
                recortados += 1
            vals = [
                o.evento.payload["valor"]
                for o in super_nodo.inner_nodes
                if o.id != node.id and o.evento and "valor" in o.evento.payload
            ]
            if vals:
                old = v
                new = sum(vals) / len(vals) * 0.8 + old * 0.2
                new = max(-limite, min(limite, new))
                node.evento.payload["valor"] = new

        curr = {
            n.id: n.evento.payload.get("valor", 0) if n.evento else 0
            for n in super_nodo.inner_nodes
        }
        max_delta = max(abs(curr[k] - prev.get(k, 0)) for k in curr) if curr else 0
        prev = curr
        if max_delta < tol:
            tasa = recortados / total if total else 0
            if tasa > 0.5:
                return {
                    "resultado": "PERSISTENCIA FALSA",
                    "motivo": f"Convergió, pero {tasa*100:.1f}% fue recortado por límite {limite}. Es saturación, no identidad.",
                    "convergencia_real": False,
                    "tasa_recorte": tasa,
                }
            return {
                "resultado": "CONVERGENCIA REAL",
                "tasa_recorte": tasa,
                "convergencia_real": True,
            }

    tasa = recortados / total if total else 0
    return {
        "resultado": "NO CONVERGIÓ",
        "tasa_recorte": tasa,
        "convergencia_real": False,
    }


def kosaraju_iterative(nodes: Dict[str, DAXNode]):
    visited = set()
    order = []
    for s in nodes:
        if s in visited:
            continue
        st = [(s, 0)]
        visited.add(s)
        while st:
            v, idx = st[-1]
            deps = list(nodes[v].deps)
            if idx < len(deps):
                w = deps[idx]
                st[-1] = (v, idx + 1)
                if w in nodes and w not in visited:
                    visited.add(w)
                    st.append((w, 0))
            else:
                order.append(v)
                st.pop()
    rev = defaultdict(list)
    for nid, node in nodes.items():
        for d in node.deps:
            if d in nodes:
                rev[d].append(nid)
    visited.clear()
    sccs = []
    for v in reversed(order):
        if v in visited:
            continue
        comp = []
        dq = deque([v])
        visited.add(v)
        while dq:
            u = dq.popleft()
            comp.append(u)
            for w in rev[u]:
                if w not in visited:
                    visited.add(w)
                    dq.append(w)
        sccs.append(comp)
    return sccs


def kahn(nodes: Dict[str, DAXNode]):
    indeg = {n: 0 for n in nodes}
    adj = defaultdict(list)
    for nid, node in nodes.items():
        for dep in node.deps:
            if dep in nodes:
                adj[dep].append(nid)
                indeg[nid] += 1
    q = deque([n for n, d in indeg.items() if d == 0])
    orden = []
    while q:
        u = q.popleft()
        orden.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return orden, len(orden) == len(nodes)


class StarkCore:
    def __init__(self):
        self.nodes: Dict[str, DAXNode] = {}

    def add(self, n):
        self.nodes[n.id] = n

    def evaluar(self):
        print("\n=== STARKCORE v4.5 EMANTERGIA + ENTRELUMBRE ===")
        orden, ok = kahn(self.nodes)
        if ok:
            print(f" DAG limpio: {orden}")
            return orden
        sccs = kosaraju_iterative(self.nodes)
        ciclos = [
            s for s in sccs
            if len(s) > 1 or (len(s) == 1 and s[0] in self.nodes[s[0]].deps)
        ]
        for ciclo in ciclos:
            print(f"\n Ciclo detectado: {ciclo}")
            if ciclo_es_OBS_puro(ciclo, self.nodes):
                if ciclo_es_intencional(ciclo, self.nodes):
                    print("  -> OBS dialógico intencional (cerebros en loop) -> Super-Nodo REL cerrado")
                    sid = condensar_como_super_nodo_cerrado(ciclo, self.nodes)
                    res = ejecutar_fijo(self.nodes[sid])
                    print(f"  Resultado: {res}")
                else:
                    es_agua = any(
                        "agua" in self.nodes[n].evento.tipo
                        for n in ciclo if self.nodes[n].evento
                    )
                    if es_agua:
                        desenrollar(ciclo, self.nodes, vueltas=3)
                    else:
                        sid = condensar_como_super_nodo_cerrado(ciclo, self.nodes)
                        res = ejecutar_fijo(self.nodes[sid])
                        print(f"  Resultado: {res}")
            else:
                has_pred = any(
                    self.nodes[n].evento and self.nodes[n].evento.tag == DataTag.PRED
                    for n in ciclo
                )
                if has_pred:
                    debil = min(ciclo, key=lambda x: self.nodes[x].conf)
                    print(f"  Nivel B PRED - rompiendo débil {debil}")
                    for n in ciclo:
                        if debil in self.nodes[n].deps:
                            self.nodes[n].deps.discard(debil)
                            break
                else:
                    sid = condensar_como_super_nodo_cerrado(ciclo, self.nodes)
                    res = ejecutar_fijo(self.nodes[sid])
                    print(f"  Resultado: {res}")
        return self.evaluar()


if __name__ == "__main__":
    sc = StarkCore()
    sc.add(DAXNode("agua", Evento("e1", "agua", {"valor": 1}, DataTag.OBS, 1.0), deps={"liberacion"}))
    sc.add(DAXNode("retencion", Evento("e2", "agua", {"valor": 2}, DataTag.OBS, 1.0), deps={"agua"}))
    sc.add(DAXNode("liberacion", Evento("e3", "agua", {"valor": 3}, DataTag.OBS, 1.0), deps={"retencion"}))
    sc.add(DAXNode("b1", Evento("e4", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b3"}))
    sc.add(DAXNode("b2", Evento("e5", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b1"}))
    sc.add(DAXNode("b3", Evento("e6", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b2"}))
    sc.add(DAXNode("cerebroA", Evento("e7", "enojo", {"valor": 8}, DataTag.OBS, 1.0, {"a": 1}, intencional=True), deps={"cerebroB"}))
    sc.add(DAXNode("cerebroB", Evento("e8", "enojo", {"valor": 8}, DataTag.OBS, 1.0, {"b": 1}, intencional=True), deps={"cerebroA"}))
    print(sc.evaluar())
