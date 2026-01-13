## Computer Lab Inventory

Flask app to manage lab devices, allocations, and maintenance.

### Prerequisites
- Python 3.9+
- pip

### Setup
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Run
```bash
python run.py
```

App starts at `http://127.0.0.1:5000`.

### Notes
- The app stores data in Excel files under `computer_lab_inventory/database/`.
- Authentication is disabled; login/logout removed.

### Deploying to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your_repo_url>
git push -u origin main
```


