"""CEUNIA basic input validator.

These checks establish only basic input acceptance. They do not establish
semantic correctness, low risk, factual accuracy or external validation.
"""


class CEUNIAValidator:
    def __init__(self):
        self.history = []

    def evaluate(self, data):
        nonempty = data is not None and data != ""
        result = {
            "input_nonempty": bool(nonempty),
            "status": "BASIC_INPUT_CHECKS_PASSED" if nonempty else "REJECTED_EMPTY_INPUT",
            "validation_scope": "basic_presence_only",
            "risk": "NOT_ASSESSED",
        }
        self.history.append(result)
        return result

    def get_history(self):
        return list(self.history)


validator = CEUNIAValidator()


def validate(data):
    return validator.evaluate(data)
