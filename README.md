# MLOps Batch Job

## Local Run
pip install -r requirements.txt

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Run
docker build -t mlops-task .
docker run --rm mlops-task

## Notes
First (window-1) rows produce NaN rolling mean and are excluded from signal calculation.
Column names are normalized and CSV parsing is handled robustly to support real-world data inconsistencies.