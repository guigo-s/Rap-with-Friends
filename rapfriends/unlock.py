"""Small input sequence recognizer, independent of keyboard bindings."""

SEQUENCE = ("up", "up", "down", "down", "left", "right", "right", "left")


class SequenceInput:
    def __init__(self):
        self.reset()

    def reset(self):
        self.buffer = ()

    def feed(self, direction, repeat=False):
        if repeat:
            return False
        if direction not in ("up", "down", "left", "right"):
            self.reset()
            return False
        self.buffer = (self.buffer + (direction,))[-len(SEQUENCE):]
        if self.buffer == SEQUENCE:
            self.reset()
            return True
        return False
