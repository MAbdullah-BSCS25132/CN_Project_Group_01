# CN Project 01: Secure Full-Stack Web Application (Phase 1)

Computer Networks course project, ITU Lahore. Phase 1 covers the FastAPI backend, PostgreSQL database, and socket programs (`server.py` / `client.py`).

## Project structure

```
backend/        FastAPI app (app/), requirements.txt, .env.example
sockets/        server.py, client.py (TCP, port 9000)
docs/           Phase1_Report.md, q_and_a.md, evidence/ (screenshots)
```

## Requirements

- Linux (tested on Arch Linux and Pop!_OS), Git
- Python 3.12 (we use `uv` so the system Python version does not matter)
- PostgreSQL (the manual says 16; Arch has 18.7, Pop!_OS may have a different version, check with `psql --version`)

## 1. Clone and set up Python

```bash
sudo apt update
sudo apt install -y git curl netcat-openbsd postgresql
curl -LsSf https://astral.sh/uv/install.sh | sh     # installs uv; restart the terminal afterwards

git clone https://github.com/MAbdullah-BSCS25132/CN_Project_Group_01.git
cd CN_Project_Group_01/backend
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. PostgreSQL

```bash
sudo systemctl enable --now postgresql
sudo -u postgres psql -c "CREATE USER cn_user WITH PASSWORD 'choose_a_strong_password';"
sudo -u postgres createdb -O cn_user cn_project
ss -tln | grep 5432      # must show 127.0.0.1:5432 only, never 0.0.0.0
```

## 3. Environment file

```bash
cp .env.example .env
```

Edit `.env`:

- `DATABASE_URL=postgresql://cn_user:<password>@127.0.0.1:5432/cn_project`
  (special characters in the password must be URL-encoded, for example `@` becomes `%40` and `!` becomes `%21`)
- `SERVER_IP` = this laptop's LAN IP (`ip -4 -brief addr`)
- `JWT_SECRET`: `python -c "import secrets; print(secrets.token_urlsafe(48))"`
- `FERNET_KEY`: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
- `COOKIE_SECURE=false` (Phases 1-2)

`.env` is in `.gitignore` and must never be committed.

## 4. Run the backend

```bash
cd backend
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Interactive API docs: http://127.0.0.1:8000/docs

Main endpoints under `/api/v1`: `health`, `whoami`, `auth/register`, `auth/login`, `auth/logout`, `auth/me`, `auth/change-password`, `profile`, `records`, `admin/users`.

## 5. Socket programs

Server (on the laptop that hosts everything):

```bash
cd sockets
python server.py 127.0.0.1                      # tests 1 and 2
python server.py 0.0.0.0 <this_laptops_LAN_IP>  # tests 3 and 4
```

Client:

```bash
python client.py <server_ip> hello hold         # "hold" keeps the connection open so ss -tnp can show it
```

| Test | Server binds to | Client connects to | Client runs on | Expected |
|---|---|---|---|---|
| 1 | 127.0.0.1 | 127.0.0.1 | same PC | Connected, LOCAL |
| 2 | 127.0.0.1 | server's LAN IP | partner's PC | Connection refused |
| 3 | 0.0.0.0 | server's LAN IP | same PC | Connected, LOCAL |
| 4 | 0.0.0.0 | server's LAN IP | partner's PC | Connected, REMOTE |

## 6. Testing from the second laptop (Pop!_OS)

Both laptops must be on the same Wi-Fi/hotspot. Replace `<server_ip>` with the other laptop's LAN IP.

```bash
ping -c 4 <server_ip>
python sockets/client.py <server_ip> hello hold            # test 2 and test 4
curl http://<server_ip>:8000/api/v1/whoami                 # must say "remote"
curl http://<server_ip>:8000/api/v1/health
nc -vz <server_ip> 5432                                    # must fail (database is local only)
```

Save screenshots into `docs/evidence/`.

## Troubleshooting

- **Connection timed out instead of refused:** a firewall or the network dropped the reply. Check on the server laptop with `sudo tcpdump -ni <wifi_interface> tcp port 9000`: a SYN followed by `Flags [R.]` means the server did refuse.
- **Test 4 cannot connect:** if `sudo ufw status` shows active, run `sudo ufw allow 9000/tcp` and `sudo ufw allow 8000/tcp`. Some hotspots block device-to-device traffic (client isolation); try another hotspot.
- **`uvicorn: command not found`:** activate the venv (`source .venv/bin/activate`) or use `.venv/bin/python -m uvicorn ...`.
- **Database errors on start:** check that PostgreSQL is running (`systemctl status postgresql`) and that `DATABASE_URL` in `.env` is correct and URL-encoded.

## Team

- MAbdullah-BSCS25132
- MMasoom - BSCS25142