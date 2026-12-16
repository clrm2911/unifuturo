# Corre contra un esquema Oracle desechable (ut_test). Ver el plan para el comando.
import os
import sys
import unittest

import oracledb

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app2

DSN = app2.dsn


def setUpModule():
    with oracledb.connect(user='system', password=os.environ['ORACLE_SYSTEM_PASSWORD'], dsn=DSN) as con:
        cur = con.cursor()
        try:
            cur.execute('DROP USER ut_test CASCADE')
        except oracledb.DatabaseError as e:
            if 'ORA-01918' not in str(e):
                raise
        cur.execute('CREATE USER ut_test IDENTIFIED BY ut1234')
        cur.execute('GRANT CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, UNLIMITED TABLESPACE TO ut_test')
    app2.usuario, app2.password = 'ut_test', 'ut1234'
    app2.app.testing = True
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'creacion_tablas.sql')
    with open(ruta, encoding='utf-8') as f, oracledb.connect(user='ut_test', password='ut1234', dsn=DSN) as con:
        cur = con.cursor()
        for sentencia in f.read().split(';'):
            if sentencia.strip():
                cur.execute(sentencia)
        con.commit()


def db(sql, params=None):
    with oracledb.connect(user='ut_test', password='ut1234', dsn=DSN) as con:
        cur = con.cursor()
        cur.execute(sql, params or {})
        filas = cur.fetchall() if cur.description else None
        con.commit()
        return filas


def cliente():
    return app2.app.test_client()


def login_student(c, nombre, clave='1'):
    return c.post('/login', data={'form_type': 'login', 'usuario': nombre, 'contrasena': clave})


def login_admin(c):
    return c.post('/administrador/login', data={'usuario': 'admin', 'contrasena': '1'})


def register(c, nombre):
    return c.post('/login', data={'form_type': 'register', 'usuario1': nombre, 'contrasena1': '1',
                                  'graduation_place': 'Primer ingreso'})


class T0Smoke(unittest.TestCase):
    def test_inicio_y_datos(self):
        self.assertEqual(cliente().get('/').status_code, 200)
        self.assertEqual(db('SELECT COUNT(*) FROM programa')[0][0], 4)


class T1SesionAdmin(unittest.TestCase):
    def test_anonimo_no_entra(self):
        c = cliente()
        for ruta in ('/administrador/dashboard', '/administrador/programas'):
            r = c.get(ruta)
            self.assertEqual((r.status_code, r.location), (302, '/administrador/login'), ruta)
        for ruta in ('/administrador/programas/guardar', '/administrador/asignaturas/guardar'):
            self.assertEqual(c.post(ruta, data={}).status_code, 401, ruta)

    def test_sesion_por_navegador_y_logout(self):
        a, b = cliente(), cliente()
        login_admin(a)
        self.assertEqual(a.get('/administrador/dashboard').status_code, 200)
        self.assertEqual(b.get('/administrador/dashboard').status_code, 302)
        a.get('/administrador/logout')
        self.assertEqual(a.get('/administrador/dashboard').status_code, 302)


class T2SesionEstudiante(unittest.TestCase):
    def ids(self, c):
        return sorted({p['id_ins'] for p in c.get('/obtener_pagos').get_json()})

    def test_cada_navegador_ve_lo_suyo_y_logout(self):
        juan, ana, nadie = cliente(), cliente(), cliente()
        login_student(juan, 'Juan')
        login_student(ana, 'Ana')
        self.assertEqual(self.ids(juan), [1])
        self.assertEqual(self.ids(ana), [2])
        self.assertEqual(self.ids(nadie), [])
        r = juan.get('/logout')
        self.assertEqual((r.status_code, r.location), (302, '/login'))
        self.assertEqual(self.ids(juan), [])

    def test_logout_no_cierra_admin(self):
        c = cliente()
        login_admin(c)
        login_student(c, 'Juan')
        c.get('/logout')
        self.assertEqual(c.get('/administrador/dashboard').status_code, 200)


class T3SoloLoPropio(unittest.TestCase):
    def pago1(self):
        return db('SELECT estado_pago FROM pago WHERE id_pago=1')[0][0]

    def credito(self, c):
        return c.post('/guardar_homologaciones', json={'texto': 'x', 'homologaciones': [{'id_solicitud': 1, 'nombre': 'AjenaT3'}]})

    def test_anonimo_y_ajeno(self):
        nadie, ana, juan = cliente(), cliente(), cliente()
        login_student(ana, 'Ana')
        login_student(juan, 'Juan')
        self.assertEqual(nadie.post('/confirmar_pago', json={'id': 1}).status_code, 401)
        self.assertEqual(self.credito(nadie).status_code, 401)
        self.assertEqual(ana.post('/confirmar_pago', json={'id': 1}).status_code, 404)
        self.assertEqual(self.credito(ana).status_code, 403)
        self.assertEqual(self.pago1(), 'Pendiente')
        self.assertEqual(db("SELECT COUNT(*) FROM homologacion WHERE nom_as='AjenaT3'")[0][0], 0)
        self.assertEqual(juan.post('/confirmar_pago', json={'id': 1}).status_code, 200)
        self.assertEqual(self.pago1(), 'Pagado')


class T4CrearAsignatura(unittest.TestCase):
    def test_crear(self):
        c = cliente()
        login_admin(c)
        r = c.post('/administrador/asignaturas/guardar', data={'es_nuevo': '1', 'id_pro': '2', 'semestre': '3', 'nombre': 'Hidraulica'})
        self.assertEqual((r.status_code, r.get_json()['success']), (200, True), r.get_json())
        self.assertEqual(db("SELECT COUNT(*) FROM asignatura WHERE id_pro=2 AND nom='Hidraulica'")[0][0], 1)


class T5EditarAsignatura(unittest.TestCase):
    def editar(self, c, orig):
        return c.post('/administrador/asignaturas/guardar', data={'id_as': '1', 'id_pro': '1', 'id_pro_orig': orig,
                                                                 'semestre': '2', 'nombre': 'Programacion Editada'})

    def test_editar(self):
        c = cliente()
        login_admin(c)
        pagina = c.get('/administrador/asignaturas/editar/1/1').get_data(as_text=True)
        self.assertIn('name="id_pro_orig" value="1"', pagina)
        antes = db('SELECT COUNT(*) FROM asignatura')[0][0]
        r = self.editar(c, '1')
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertEqual(db('SELECT nom, semestre FROM asignatura WHERE id_as=1 AND id_pro=1')[0], ('Programacion Editada', 2))
        self.assertEqual(db('SELECT COUNT(*) FROM asignatura')[0][0], antes)
        self.assertEqual(self.editar(c, '3').status_code, 404)


class T6SinDuplicados(unittest.TestCase):
    datos = {'nombrePrograma': 'Ingeniería civil', 'datosFormulario': {'requisito_3': '123'},
             'requisitos': [{'tipo': 'info personal', 'id_re': 3, 'nom_con': 'Cedula'}]}

    def test_la_base_de_datos_rechaza_duplicados(self):
        with self.assertRaises(oracledb.IntegrityError):
            db("INSERT INTO solicitud VALUES (solicitud_seq.NEXTVAL, 1, 1, 'Pendiente')")

    def test_una_sola_solicitud(self):
        c = cliente()
        self.assertEqual(c.post('/guardar_requisitos', json=self.datos).status_code, 401)
        register(c, 'dupT6')
        self.assertEqual(c.post('/guardar_requisitos', json={**self.datos, 'nombrePrograma': 'No existe'}).status_code, 404)
        self.assertEqual(c.post('/guardar_requisitos', json=self.datos).status_code, 200)
        self.assertEqual(c.post('/guardar_requisitos', json=self.datos).status_code, 409)
        for tabla in ('solicitud', 'contenido', 'pago'):
            sql = (f"SELECT COUNT(*) FROM {tabla} WHERE id_ins IN (SELECT s.id_ins FROM solicitud s "
                   "JOIN usuario u ON u.id_usuario=s.id_usuario WHERE u.nombre='dupT6')")
            self.assertEqual(db(sql)[0][0], 1, tabla)


class T8ErroresDelServidor(unittest.TestCase):
    def existe(self, c, programa):
        r = c.get('/verificar_solicitud', query_string={'programa': programa})
        self.assertEqual(r.status_code, 200, r.get_json())
        return r.get_json()['existe']

    def test_verificar_solicitud(self):
        nuevo, juan = cliente(), cliente()
        register(nuevo, 'nuevoT8')
        login_student(juan, 'Juan')
        self.assertFalse(self.existe(nuevo, 'Ingeniería civil'))
        self.assertTrue(self.existe(juan, 'Ingeniería de Sistemas'))
        self.assertFalse(self.existe(juan, 'No existe'))

    def test_solicitudes_usuario(self):
        c = cliente()
        login_student(c, 'Carlos')
        self.assertEqual(c.get('/solicitudes_usuario').get_json(),
                         [{'nombrePrograma': 'Ingeniería industrial', 'pagado': True}])


class T9EliminarPrograma(unittest.TestCase):
    tablas = ('programa', 'asignatura', 'configurar', 'requisitos')

    def cuantos(self, id_pro):
        return [db(f'SELECT COUNT(*) FROM {t} WHERE id_pro=:id', {'id': id_pro})[0][0] for t in self.tablas]

    def test_con_solicitudes_no_se_borra(self):
        c = cliente()
        login_admin(c)
        antes = self.cuantos(1)
        self.assertEqual(c.post('/administrador/programas/eliminar/1').status_code, 409)
        self.assertEqual(self.cuantos(1), antes)

    def test_sin_solicitudes_se_borra_todo(self):
        db("INSERT INTO programa (id_pro, nombre) VALUES (99, 'DesechableT9')")
        db("INSERT INTO asignatura (id_as, id_pro, nom) VALUES (99, 99, 'x')")
        db("INSERT INTO configurar VALUES (1, 99)")
        db("INSERT INTO requisitos (id_re, id_pro, nom) VALUES (99, 99, 'x')")
        nadie, c = cliente(), cliente()
        r = nadie.post('/administrador/programas/eliminar/99')
        self.assertEqual((r.status_code, r.location), (302, '/administrador/login'))
        login_admin(c)
        self.assertEqual(c.post('/administrador/programas/eliminar/99').status_code, 302)
        self.assertEqual(self.cuantos(99), [0, 0, 0, 0])
