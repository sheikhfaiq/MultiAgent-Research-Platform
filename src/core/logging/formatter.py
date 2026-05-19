import logging

class SimpleFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return super().format(record)
