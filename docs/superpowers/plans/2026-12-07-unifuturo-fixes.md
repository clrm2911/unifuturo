# UniFuturo Bug Fixes Implementation Plan

> **For agentic workers:** follow superpowers:subagent-driven-development, task by task. Steps per task: plan, failing test, build, full test run, checkpoint.

**Goal:** Fix the 7 bugs found when testing `app2.py` against a real Oracle database.

**Architecture:** Smallest edits to `app2.py` and two frontend files. Global user objects become Flask `session` keys. Tests use `unittest` and the Flask test client against a disposable Oracle schema.

**Tech Stack:** Flask, python-oracledb, Oracle XE (container `oracle-xe`), stdlib `unittest` in a `python:3.12-slim` image.

**Spec:** the bug list from the 2026-12-07 test run (this file's task titles).

## Global Constraints
- No refactor, no new features. UI and error text in Spanish.
- SQL schema unchanged except one `UNIQUE (id_usuario, id_pro)` constraint on `solicitud` (Task 6).
- Student endpoints answer `{'error': ...}`; admin AJAX answers `{"success": False, "message": ...}`.
- All paths are relative to `UniFuturo_fixed/` (the parent path has spaces: quote it). The original zip is never touched.
- Line numbers refer to the untouched `app2.py`; after Task 1, locate code with `grep -n`.

## Review Focus
1. Random secret key per start: a restart logs everyone out unless `UNIFUTURO_SECRET` is set.
2. A missed `admin=administrador` inside a rarely hit `except` branch.
3. Other JS callers (`form.js` lines 8, 501-520, 782) ignore the new 401/403/404.
4. Duplicate applications already in a live DB stay there and block reapplying.
5. No DB connection still crashes most routes (existing, not fixed).

## Task 0: Test harness
**Create:** `tests/test_app.py`
- Image (once): `printf 'FROM python:3.12-slim\nRUN pip install --no-cache-dir flask oracledb\n' | docker build -t unifuturo-test -`
- Run: `docker run --rm --network host -v "$PWD":/app -w /app -e PYTHONDONTWRITEBYTECODE=1 unifuturo-test python -m unittest discover -s tests -v`
- `setUpModule`: as `system/***REMOVED***` on `localhost:1521/XEPDB1`: `DROP USER ut_test CASCADE` (ignore ORA-01918), create `ut_test/ut1234`, grant `CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, UNLIMITED TABLESPACE`. Load `creacion_tablas.sql` (UTF-8, split on `;`), commit.
- `import app2` (no DB calls on import), then set `app2.usuario='ut_test'`, `app2.password='ut1234'`, `app2.app.testing=True`.
- Helpers: `db(sql, params)`, `login_student(c, nombre, clave)` (POST `/login`, `form_type=login`, `usuario`, `contrasena`), `login_admin(c)` (POST `/administrador/login`, `admin`/`1`), `register(c, nombre)` (`form_type=register`, `usuario1`, `contrasena1=1`, `graduation_place=Primer ingreso`).
- Seed: users Juan=1, Ana=2, Carlos=3 (password `1`); programs 1 Sistemas, 2 Civil, 3 Industrial, 4 Negocios; solicitud→program 1→1 (Juan), 2→4 (Ana), 3→3 (Carlos); pagos 1-3; program 1 has subjects 1 and 2.
- Rule: tests that write use their own registered user, or a throwaway row.
- Smoke test: `GET /` is 200; `programa` has 4 rows.

## Task 1: Admin session and real guards (bug 1)
**Modify:** `app2.py` imports, 98, 767-769, 791-793, guards, every `admin=administrador`
- `import os`, import `session`; `app.secret_key = os.environ.get('UNIFUTURO_SECRET') or os.urandom(32)`.
- Login sets `session['admin_id']`, `session['admin_nombre']`; logout pops both.
- Every `if not hasattr(administrador, 'id'):` becomes `if not session.get('admin_id'):` (798, 804, 837, 866, 900, 906, 948, 1379, 1401, 1485, 1529, 1558, 1598, 1627).
- 866 redirects to `'/administrador/login'` (leading slash).
- `guardar_programa` (969) gets a guard before its `try`: 401 `{"success": False, "message": "Acceso no autorizado"}`.
- `admin=administrador` becomes `admin={'nombre': session.get('admin_nombre')}`. Delete line 98.
- **Tests:** anonymous `GET /administrador/dashboard` and `/administrador/programas` are 302 to `/administrador/login`; anonymous POST to `programas/guardar` and `asignaturas/guardar` are 401; after client A logs in, a new client B still gets 302; after A logs out, A gets 302.

## Task 2: Student session and logout (bug 2)
**Modify:** `app2.py` 97, 387-611, 670-734, 1163-1363; `templates/formulario.html:56`
- Login and register set `session['user_id']=resultado[0]`.
- 678 uses `resultado[3]` instead of `persona.tipo` (read it before `resultado` is reassigned).
- Every `persona.id` becomes `session.get('user_id')`. In `formulario()` drop `persona.name`/`persona.nombre` (use the local `nombre`, `""` at 550). Delete line 97.
- New route `logout()` at `/logout`: `session.pop('user_id', None)`, redirect to `url_for('login')`. Not `session.clear()`.
- `formulario.html:56` links to `url_for('logout')`.
- **Tests:** Juan sees `id_ins` 1 in `/obtener_pagos`; an anonymous client gets `[]`; Ana sees only `id_ins` 2; after `/logout` (302 to `/login`) Juan gets `[]`; logout keeps an admin session on the same client.

## Task 3: Ownership on writes (bug 2)
**Modify:** `app2.py` `confirmar_pago` (1275), `guardar_homologaciones` (410)
- Both: 401 `{'error': 'Debe iniciar sesión'}` without a user (no undefined cursor in `finally`).
- `confirmar_pago`: add `AND id_usuario=:uid`; `rowcount == 0` gives 404 `{'error': 'Pago no encontrado'}`.
- `guardar_homologaciones`: verify every `id_solicitud` belongs to the user, else 403 `{'error': 'Solicitud no autorizada'}` and insert nothing.
- **Tests:** anonymous 401 on both; Ana paying pago 1 gets 404 and it stays `Pendiente`; Juan gets 200 and it becomes `Pagado`; Ana posting credit for `id_solicitud` 1 gets 403 with no new row.

## Task 4: Create subject (bug 3)
**Modify:** `app2.py` 1435-1446
- `id_var = cursor.var(oracledb.NUMBER)`; pass it as `:id_as`; `id_as = id_var.getvalue()[0]` replaces `fetchone()`.
- **Test:** admin POST (`es_nuevo=1, id_pro=2, semestre=3, nombre=Hidraulica`) is 200 `success` true and exactly one such row exists.

## Task 5: Edit subject (bug 4)
**Modify:** `app2.py` 1448-1462; `templates/Administrador/formulario-asignaturas.html:42`
- Remove the `# <--` comment inside the SQL string.
- Template, inside `{% if asignatura %}`: `<input type="hidden" name="id_pro_orig" value="{{ asignatura[1] }}">`.
- `WHERE id_as = :id_as AND id_pro = :id_pro_orig`; `rowcount == 0` gives 404 `{"success": False, "message": "Asignatura no encontrada"}`.
- **Tests:** edit page for 1/1 contains the hidden field; editing (1,1) changes `nom` and `semestre` with the row count unchanged; `id_pro_orig=3` gives 404.

## Task 6: Duplicate applications, server (bug 5)
**Modify:** `app2.py` `guardar_requisitos` (1142-1232)
In order: no user 401; unknown program 404 `{'error': 'Programa no encontrado'}`; existing (user, program) 409 `{'error': 'Ya existe una solicitud para este programa'}`; `INSERT ... RETURNING id_ins INTO :id_ins` (delete the re-SELECT); a single `commit()` at the end.
- `creacion_tablas.sql`: add `CONSTRAINT uq_solicitud UNIQUE (id_usuario, id_pro)` to `solicitud`. A race that hits it (`oracledb.IntegrityError`, ORA-00001) answers the same 409.
- Existing database: `ALTER TABLE solicitud ADD CONSTRAINT uq_solicitud UNIQUE (id_usuario, id_pro);` (remove duplicates first).
- **Tests:** a direct duplicate `INSERT` raises `IntegrityError`; anonymous 401; unknown program 404; a new user applying to Ingeniería civil (`requisitos=[{'tipo':'info personal','id_re':3,'nom_con':'Cedula'}]`, `datosFormulario={'requisito_3':'123'}`) gets 200 with one solicitud, contenido and pago; repeating gives 409 and still one solicitud.

## Task 7: Show server errors in the form (bug 5)
**Modify:** `static/Formulario/form.js` 296-300
- Before the success modal: `if (data.error) { mostrarModalAdvertencia(data.error); return; }`.
- **Test:** `docker run --rm -v "$PWD":/app node:20-slim node --check /app/static/Formulario/form.js`. The modal itself needs a manual browser check.

## Task 8: Two server errors (bug 7)
**Modify:** `app2.py` `verificar_solicitud` (1340), `solicitudes_usuario` (481)
- `verificar_solicitud`: unknown program returns `{'existe': False}`; delete the first SELECT and `soli`/`id_ins`.
- `solicitudes_usuario`: `SELECT p.nombre, pg.estado_pago FROM solicitud s JOIN programa p ON s.id_pro=p.id_pro LEFT JOIN pago pg ON pg.id_ins=s.id_ins WHERE s.id_usuario=:id`; `pagado` is `row[1] == 'Pagado'`.
- **Tests:** new user gets `existe` false; Juan with Ingeniería de Sistemas gets true; unknown program is 200 false; Carlos gets `[{'nombrePrograma':'Ingeniería industrial','pagado':True}]`.

## Task 9: Delete a program safely (bug 6)
**Modify:** `app2.py` `eliminar_programa` (947)
- Any `solicitud` for the program: 409 `"No se puede eliminar el programa porque tiene solicitudes asociadas"`.
- Otherwise delete `asignatura`, `configurar`, `requisitos`, then `programa`, in one transaction.
- **Tests:** program 1 gives 409 with all counts unchanged; a throwaway program with child rows deletes (302) leaving none; anonymous gets 302 to login.

## Final review
One review of the whole diff against this plan, then restart `uni-app` on the fixed copy.

## Not in scope
`form.js:730` probable ReferenceError; unchecked transfer-credit fetch; missing `verificar-nombre` route; plaintext passwords; `debug=True`; `app.py` exposes unauthenticated create/drop table routes; `/formulario` reachable without login.
