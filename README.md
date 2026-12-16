# UniFuturo: university admissions portal

A Flask + Oracle web app for a university admissions process. Applicants register, pick a program, fill in its requirements, pay the enrollment fee and request transfer credits (homologations). Administrators manage programs, subjects, requirements and review every application.

It started as a course project. I later ran it against a real Oracle database, found the bugs that broke it, and fixed them one by one, each with an automated test.

## Why it's interesting

- **Bug fixing with tests first.** Every fix in the history (`Task 0` to `Task 9`) adds a test that failed before the change: per-browser sessions instead of global user objects, real admin access guards, students can only touch their own payments and credits, one application per student and program (a `UNIQUE` constraint), creating and editing subjects, and safe program deletion.
- **Tests against a real database.** `tests/test_app.py` creates a disposable Oracle schema (`ut_test`), loads `creacion_tablas.sql` and drives the app with the Flask test client. `tests/test_form.js` checks that the frontend only reports success when the server confirms it.
- **No secrets in the code.** Database credentials come from environment variables (see `.env.example`); the Git history was cleaned of an old hard-coded password.

## Stack

Python, Flask, python-oracledb, Oracle Database (XE), Jinja templates, vanilla JavaScript and CSS, `unittest`, Node.js (frontend test), Docker (test runner).

## Run it

You need Python 3, an Oracle database (for example Oracle XE with the `XEPDB1` service) and a user that can create tables and sequences.

```sh
pip install flask oracledb

cp .env.example .env              # set your Oracle user and password
set -a; . ./.env; set +a          # load the variables in this shell

# create the tables, sequences and demo data with your Oracle client, e.g.
sqlplus "$ORACLE_USER/$ORACLE_PASSWORD@//$ORACLE_HOST:$ORACLE_PORT/$ORACLE_SERVICE" @creacion_tablas.sql

python app2.py                    # http://127.0.0.1:5000
```

| Variable | Used for |
|----------|----------|
| `ORACLE_USER`, `ORACLE_PASSWORD` | App database user |
| `ORACLE_HOST`, `ORACLE_PORT`, `ORACLE_SERVICE` | Connection (defaults `localhost`, `1521`, `XEPDB1`) |
| `UNIFUTURO_SECRET` | Flask session key (optional; without it, a restart logs everyone out) |
| `ORACLE_SYSTEM_PASSWORD` | Tests only: creates and drops the `ut_test` schema |

The demo data includes an admin (`admin` / `1`) at `/administrador/login` and three applicants (`Juan`, `Ana`, `Carlos`, password `1`) at `/login`.

## Tests

```sh
# one time: an image with Flask and the Oracle driver
printf 'FROM python:3.12-slim\nRUN pip install --no-cache-dir flask oracledb\n' | docker build -t unifuturo-test -

./run_tests.sh                    # needs the Oracle database running and the variables loaded
```

## Structure

```
app2.py               the application (routes, sessions, database access)
app.py                older helper that creates or drops the tables through HTTP
creacion_tablas.sql   schema, sequences and demo data
templates/            applicant pages and the Administrador/ panel
static/               CSS, JavaScript and images per page
tests/                Oracle integration tests and the frontend test
run_tests.sh          runs both test suites in containers
```

## Known limitations

This is a learning project, not production code: passwords are stored in plain text, most routes fail if the database is down, and the UI is in Spanish.
