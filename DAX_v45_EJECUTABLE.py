"""Punto de entrada ejecutable de StarkCore DAX v4.5."""
from src.dax_core import (
    DataTag, TipoCiclo, Evento, DAXNode, StarkCore,
    desenrollar, condensar_como_super_nodo_cerrado, ejecutar_fijo,
    kosaraju_iterative, kahn,
)


def main():
    sc = StarkCore()
    sc.add(DAXNode("agua", Evento("e1", "agua", {"valor": 1}, DataTag.OBS, 1.0), deps={"liberacion"}))
    sc.add(DAXNode("retencion", Evento("e2", "agua", {"valor": 2}, DataTag.OBS, 1.0), deps={"agua"}))
    sc.add(DAXNode("liberacion", Evento("e3", "agua", {"valor": 3}, DataTag.OBS, 1.0), deps={"retencion"}))
    sc.add(DAXNode("b1", Evento("e4", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b3"}))
    sc.add(DAXNode("b2", Evento("e5", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b1"}))
    sc.add(DAXNode("b3", Evento("e6", "benceno", {"valor": 5}, DataTag.OBS, 1.0), deps={"b2"}))
    sc.add(DAXNode("cerebroA", Evento("e7", "enojo", {"valor": 8}, DataTag.OBS, 1.0, {"a": 1}, intencional=True), deps={"cerebroB"}))
    sc.add(DAXNode("cerebroB", Evento("e8", "enojo", {"valor": 8}, DataTag.OBS, 1.0, {"b": 1}, intencional=True), deps={"cerebroA"}))
    return sc.evaluar()


if __name__ == "__main__":
    main()
