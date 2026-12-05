# Computer Networks Project 01: Phase 1 Report

**Backend, Database & Sockets**  
Group 01  
**Student # 01:** Muhammad Abdullah ( BSCS-25132 )
**Student # 02:** Muhammad Masoom ( BSCS-25142 )

Repository: https://github.com/MAbdullah-BSCS25132/CN_Project_Group_01

## 1. Setup

- OS: Arch Linux (GNOME)
- Python: Python virtual environment (`.venv`)
- Backend: FastAPI
- ORM: SQLAlchemy
- Database driver: psycopg
- Database: PostgreSQL 18.7
- Server LAN IP: `192.168.100.184`
- Second laptop IP: `192.168.100.9`

## 2. Socket Tests (server.py / client.py)

| Test | Server binds to | Client connects to | Client runs on | Result |
|---|---|---|---|---|
| 1 | 127.0.0.1 | 127.0.0.1 | Same PC | Connected, LOCAL, client IP 127.0.0.1 |
| 2 | 127.0.0.1 | 192.168.100.184 | Second laptop | Connection refused / timed out |
| 3 | 0.0.0.0 | 192.168.100.184 | Same PC | Connected, LOCAL, client IP 192.168.100.184 |
| 4 | 0.0.0.0 | 192.168.100.184 | Second laptop | Connected, REMOTE, client IP 192.168.100.9 |

![Test 1](evidence/test1_ss.png)

![Test 2](evidence/test2_ss.png)

![Test 3](evidence/test3_ss.png)

![Test 4](evidence/test4_ss.png)

**Test 2 note:** The client displayed a timeout, while server-side tcpdump showed an incoming SYN followed by a TCP RST. This indicates that the server refused the connection because it was listening only on the loopback interface.

## 3. Network Connections

The backend communicates with PostgreSQL over the local loopback interface. Both ends of the database connection use `127.0.0.1` on port `5432`. PostgreSQL also listens on `::1:5432`.

![Backend and database connections](evidence/backend_db_ss.png)

![Database listening sockets](evidence/db_listen_ss.png)

## 4. whoami Endpoint

The local request identifies the client as `127.0.0.1`.

![Local whoami](evidence/whoami_local.png)

The second laptop connects remotely, and the server identifies its client IP as `192.168.100.9`.

![Remote whoami](evidence/whoami_remote.png)

## 5. Database Connectivity

The health endpoint reports a successful database connection when PostgreSQL is available.

![Health true](evidence/health_true.png)

When the database is unavailable, the health endpoint reports the failure.

![Health false](evidence/health_false.png)

The second laptop cannot connect directly to PostgreSQL on port `5432`.

![Database connection refused](evidence/db_refused.png)

## 6. REST API Status Codes

| Request | Expected status |
|---|---:|
| POST /api/v1/auth/register — invalid body | 400 |
| POST /api/v1/auth/register | 201 |
| POST /api/v1/auth/login — wrong password | 401 |
| GET /api/v1/auth/me — without cookie | 401 |
| GET /api/v1/admin/users — normal user | 403 |
| GET /api/v1/records/999 | 404 |

![REST API status codes](evidence/status_codes.png)

## 7. JWT Authentication

![JWT cookie](evidence/jwt_cookie.png)

![Decoded JWT](evidence/jwt_decode.png)

The JWT header uses HS256. Its claims include the subject, role, issued-at time, and expiry time. The token expires after 20 minutes.

A JWT is signed, not encrypted. Its payload can be decoded, but changing it invalidates the signature unless the signing secret is known. Therefore, sensitive information should not be stored in the JWT payload.

Logout removes the authentication cookie. Since the JWT is stateless, its expiry limits how long an old token remains valid.

## 8. Data Encryption

![Encrypted database row](evidence/db_row_encrypted.png)

![Profile API response](evidence/profile_api.png)

Passwords are stored as bcrypt hashes. The phone number is stored as Fernet ciphertext in the database. The API decrypts the phone number only when returning the authenticated owner's profile.

## 9. Teamwork

Work collaboratively via whatsapp chat, calls, and in-person discussion.

## 10. Questions

The answers to Q1–Q5 are provided separately in `q_and_a.md`.
