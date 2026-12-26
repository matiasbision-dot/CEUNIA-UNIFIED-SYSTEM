"""CEUNIA MVP entry point backed by the integrated local runtime.

The runtime provides durable metadata memory, meta-observation and Punto
Albedrío. It does not pretend that an external model is connected.
"""
from core.runtime import CEUNIAEngine


class CEUNIA_MVP:
    def __init__(self, database_path=None):
        self.version = "MVP v1.1"
        self.runtime = CEUNIAEngine(database_path=database_path)

    def run(self, task, task_type=None):
        result = self.runtime.run(task, task_type)
        return {
            "route": result.route,
            "task_type": result.task_type,
            "status": result.status,
            "decision": {
                "action": result.decision.action,
                "reason": result.decision.reason,
            },
            "output": result.output,
            "observation": result.observation,
            "meta_observation": result.meta_observation,
        }

    def get_memory(self, limit=50):
        return self.runtime.history(limit)


if __name__ == "__main__":
    ceunia = CEUNIA_MVP()
    result = ceunia.run("Primera prueba del núcleo integrado CEUNIA", "analysis")
    print("=== CEUNIA MVP ===")
    print(result)
    print("=== PERSISTED METADATA MEMORY ===")
    print(ceunia.get_memory())
