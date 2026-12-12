"""The agent's memory of past cases that a person has confirmed, and its connection to Supabase."""
import json
import uuid

from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from psycopg_pool import ConnectionPool

from cloudsec import config


def save_case(store, record):
    """Save a confirmed case."""
    store.put(config.PAST_CASES, str(uuid.uuid4()), record)


@tool
def find_past_cases(runtime: ToolRuntime) -> str:
    """Read the past cases that a person has confirmed."""
    hits = runtime.store.search(config.PAST_CASES, limit=30)
    if not hits:
        return "No past cases."
    return "\n\n".join("\n".join(f"{k}: {v}" for k, v in h.value.items()) for h in hits)


def load_past_cases(store):
    """Save the cases in past_cases.json, skipping any that are already there."""
    saved = {item.value.get("id") for item in store.search(config.PAST_CASES, limit=100)}
    with open(config.PAST_CASES_FILE) as f:
        for record in json.load(f):
            if record["id"] not in saved:
                save_case(store, record)


def open_database(url):
    """Connect to Supabase. Returns the pool, and a checkpointer and a store that share it."""
    pool = ConnectionPool(url, open=True, kwargs={"autocommit": True, "prepare_threshold": 0})
    pool.wait(timeout=10)
    checkpointer = PostgresSaver(pool)
    store = PostgresStore(pool)
    checkpointer.setup()
    store.setup()
    return pool, checkpointer, store
