from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from governable_agents.api.routes import router
from governable_agents.bootstrap import build_container
from governable_agents.core.errors import PlatformError

app=FastAPI(title="Governable Multi-Agent Platform",version="0.1.0")
app.state.container=build_container()
app.include_router(router)

@app.exception_handler(PlatformError)
async def platform_error_handler(_:Request,exc:PlatformError):
    return JSONResponse(status_code=exc.status_code,content={"error":{"code":exc.code,"message":exc.message,"details":exc.details}})
