"""Run a local CEUNIA runtime smoke test without external services."""
from pathlib import Path
from tempfile import TemporaryDirectory

from core.runtime import CEUNIAEngine


def main():
    with TemporaryDirectory(prefix="ceunia-runtime-") as folder:
        engine = CEUNIAEngine(str(Path(folder) / "runtime.sqlite3"))
        engine.register_handler(
            "analysis",
            lambda task, task_type: {
                "accepted_task": task,
                "task_type": task_type,
                "execution": "local_demo_handler",
            },
        )
        result = engine.run("Analizá el flujo de Punto Albedrío", "analysis")
        print({
            "status": result.status,
            "decision": result.decision.action,
            "reason": result.decision.reason,
            "output": result.output,
            "metrics": engine.metrics(),
        })


if __name__ == "__main__":
    main()
