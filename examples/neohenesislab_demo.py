"""Demo local de NEOHÉNESIS LAB Ω. No requiere dependencias externas."""
import json
from neohenesislab.core import NeohenesisLab

lab = NeohenesisLab("data/neohenesis_cycles.jsonl")
result = lab.run(
    "Estoy atravesando una transformación, pero todavía no encuentro las palabras para definirla."
)
print(json.dumps(result, ensure_ascii=False, indent=2))
print("\nVerificación de trazabilidad:")
print(json.dumps(lab.verify_chain(), ensure_ascii=False, indent=2))
