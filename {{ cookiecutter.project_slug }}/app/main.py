from __future__ import annotations

from argparse import ArgumentParser

import uvicorn

from application import application
from log import get_logger_config
from settings import SETTINGS

parser = ArgumentParser()
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, default=8080)

if __name__ == "__main__":
    args = parser.parse_args()
    uvicorn.run(application(), port=args.port, host=args.host, log_config=get_logger_config(SETTINGS))
