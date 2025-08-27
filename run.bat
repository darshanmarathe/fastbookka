call poact

@REM nodemon --exec "py main.py" -e py
@REM nodemon --exec "uvicorn main:app" -e py,rest
nodemon --exec "uvicorn main:app" -e py