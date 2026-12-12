"""The app. It has two pages:

    /cloud   the cloud page, where someone makes a folder public
    /        the review page, where a person reviews the agent's work

To run it locally, use run_local.py.
"""
import os

import gradio as gr
import uvicorn
from fastapi import FastAPI

import agent_ui
from cloud_page.routes import router

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router)
app = gr.mount_gradio_app(app, agent_ui.interface(), path="/")


def main():
    # access_log is off because the cloud page checks for changes every two seconds. Errors are still logged.
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", 7861)), access_log=False)


if __name__ == "__main__":
    main()
