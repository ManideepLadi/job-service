## Run it locally
# create an isolated environment so libraries don't pollute our system
python3 -m venv .venv
source .venv/bin/activate

# install the libraries
pip install -r requirement.txt

# start the server (--reload restarts on code changes)
uvicorn app:main:app --reload --port 8080

# health check 
curl http://localhost:8080/healtz # -> {"status":"ok"}

# in Browser open 
Fast API auto generates an interactive page at
http://localhost:8080/docs

# running unit tests
python -m pytest tests/tests_api.py -v

