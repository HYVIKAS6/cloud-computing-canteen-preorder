# Cloud-Based College Canteen Pre-Ordering

**Student:** Vikas H.Y. (4MH24CA058)  
**Course:** Cloud Computing (M23BCS505B), V Semester, Section A  
**Institution:** Maharaja Institute of Technology Mysore — Dept. of CSE (AI)  
**Faculty:** Dr. Raghavendra K.

## Quick Run on Ubuntu VM (OpenStack DevStack)

1. Copy this folder to the Ubuntu VM (for example `~/canteen`).
2. Verify Python 3, SQLite, and Flask:
   ```bash
   python3 --version
   python3 -c "import sqlite3; print(sqlite3.sqlite_version)"
   python3 -m flask --version
   ```
   If Flask is not installed (offline lab wheel folder):
   ```bash
   python3 -m pip install --no-index --find-links ~/wheels flask
   ```
3. Ensure the OpenStack security group permits ingress TCP port **22** (SSH) and TCP port **5000** (Flask HTTP) from the approved client CIDR.
4. Start the application:
   ```bash
   cd ~/canteen
   python3 app.py
   ```
5. Open `http://<VM_IP>:5000` in an authorized browser.

## Files
- `app.py` — Complete Flask + SQLite web application (`canteen.db` created automatically on first run).
- `requirements.txt` — Python package requirement (`Flask`).
- `README.md` — Deployment and run instructions.
