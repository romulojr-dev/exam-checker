# Exam Checker

This repository contains the OMRChecker project plus a small FastAPI wrapper in `api.py`.

## Setup

1. Create and activate a virtual environment.
2. Install everything from the repo root:

```bash
pip install -r requirements.txt
```

## Run the OMR checker CLI

```bash
python OMRChecker/main.py -i OMRChecker/samples/sample1
```

## Run the API

```bash
uvicorn api:app --reload
```

The API writes uploaded files to `inputs/temp` and reads results from `outputs/temp`.