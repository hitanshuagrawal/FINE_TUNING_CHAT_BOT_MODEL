# Setup

## Backend

cd Backend

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

uvicorn app:app --reload

The TinyLlama model will automatically download on first run.
