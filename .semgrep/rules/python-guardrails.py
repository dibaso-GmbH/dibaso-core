import ast
import os
import pickle
import subprocess

import yaml
from fastapi import HTTPException

from dibaso_common.errors import AppError

# ruleid: dibaso-no-raw-llm-sdk
import openai
# ruleid: dibaso-no-raw-llm-sdk
from anthropic import Anthropic
# ruleid: dibaso-no-direct-dibaso-rust
import dibaso_rust
# ok: dibaso-no-direct-dibaso-rust
from dibaso_common.phonetic import encode_cologne


def http_error():
    # ruleid: dibaso-no-httpexception
    raise HTTPException(status_code=400)


def app_error():
    # ok: dibaso-no-httpexception
    raise AppError("VALIDATION_FAILED")


def evaluate(expr):
    # ruleid: dibaso-no-eval-exec
    eval(expr)
    # ruleid: dibaso-no-eval-exec
    exec(expr)
    # ok: dibaso-no-eval-exec
    return ast.literal_eval(expr)


def run(cmd):
    # ruleid: dibaso-no-raw-subprocess
    subprocess.run(["ls", "-l"], check=True)
    # ruleid: dibaso-no-raw-subprocess, dibaso-no-shell-true
    subprocess.run(cmd, shell=True)
    # ruleid: dibaso-no-raw-subprocess
    os.system(cmd)
    # ok: dibaso-no-raw-subprocess
    return subprocess.CalledProcessError(1, cmd)


def load(text, blob):
    # ruleid: dibaso-no-unsafe-yaml
    yaml.load(text)
    # ruleid: dibaso-no-unsafe-yaml
    yaml.load(text, Loader=yaml.FullLoader)
    # ok: dibaso-no-unsafe-yaml
    yaml.safe_load(text)
    # ok: dibaso-no-unsafe-yaml
    yaml.load(text, Loader=yaml.SafeLoader)
    # ruleid: dibaso-no-pickle-load
    return pickle.loads(blob)


__all__ = ["Anthropic", "dibaso_rust", "encode_cologne", "openai"]
