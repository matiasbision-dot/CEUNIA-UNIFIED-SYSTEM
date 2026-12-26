"""Conservative CEUNIA route selection.

Only local intake is registered by default. External model names are not
advertised as available until real adapters are configured and verified.
"""
from datetime import datetime, timezone


AVAILABLE_MODELS = {"local_intake": 1.0}


class CEUNIARouter:
    def __init__(self):
        self.history = []

    def select_model(self, task_type="general"):
        selected = "local_intake"
        self.history.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task_type": task_type,
            "selected_model": selected,
            "external_model_invoked": False,
        })
        return selected

    def get_history(self):
        return list(self.history)


router = CEUNIARouter()


def ceunia_router(task_type="general"):
    return router.select_model(task_type)
