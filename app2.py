from flask import Flask, render_template, jsonify, request, url_for, redirect, session
import os, oracledb, json

app = Flask(__name__)
# Clave aleatoria en cada arranque: reiniciar cierra las sesiones
app.secret_key = os.environ.get('UNIFUTURO_SECRET') or os.urandom(32)

# Configuración de la conexión
# Credenciales por variables de entorno (ver .env.example)
usuario = os.environ.get("ORACLE_USER", "admin")
password = os.environ.get("ORACLE_PASSWORD", "")
dsn = oracledb.makedsn(
    os.environ.get("ORACLE_HOST", "localhost"),
    int(os.environ.get("ORACLE_PORT", "1521")),
    service_name=os.environ.get("ORACLE_SERVICE", "XEPDB1"),  # XE si aplica
)

# ------------------------------ Clases -------------------------------
  
class administrador:
    def __init__(self):
        self.id = None
        self.nombre = None
        self.contrasena = None

# LA CLASE DE LA PERSONA
class user:
    def __init__(self):
        self.id = None
        self.nombre = None
        self.contrasena = None
        self.tipo = None
        self.name = None # SE AGREGA EL NOMBRE

class programa:
    def __init__(self):
        self.id = None
        self.estado = None
        self.nombre = None
        self.descripcion = None
        self.nro_semestres = None
        self.costo_ins = None
        self.costo_pro = None

class asignatura:
    def __init__(self):
        self.id = None
        self.id_pro = None
        self.semestre = None
        self.nom = None
        self.descripcion = None

class configurar:
    def __init__(self):
        self.id_administrador = None
        self.id_pro = None

class requisitos:
    def __init__(self):
        self.id = None
        self.id_pro = None
        self.tipo = None
        self.nom = None
        self.descripcion = None
        self.obligatorio = None

class solicitud:
    def __init__(self):
        self.id_ins = None
        self.id_pro = None
        self.id_usuario = None
        self.estado = None

class revisar:
    def __init__(self):
        self.id_administrador = None
        self.id_ins = None

class pago:
    def __init__(self):
        self.id_pago = None
        self.id_usuario = None
        self.id_ins = None
        self.monto = None
        self.estado_pago = None

class contenido:
    def __init__(self):
        self.id_con = None
        self.id_ins = None
        self.info = None
        self.nom_con = None

class homologacion:
    def __init__(self):
        self.id_ho = None
        self.id_ins = None
        self.justificacion = None
        self.nom_as = None
        self.estado_hom = None

# ---------------------------- Instancias -----------------------------

programa = programa()
programas = []
asignatura = asignatura()
asignaturas = []
configurar = configurar()
requisito = requisitos()
requisitos = []
solicitud = solicitud()
solicitudes = []
revisar = revisar()
pago = pago()
pagos = []
contenido = contenido()
contenidos = []
homologacion = homologacion()
homologaciones = []

# -------------------- Conexión a la base de datos --------------------

def obtener_conexion():
    try:
        return oracledb.connect(user=usuario, password=password, dsn=dsn)
    except Exception as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

# -------------------- Lógica de Tablas --------------------

def eliminar_tablas():
    conexion = obtener_conexion()
    if not conexion:
        print("❌ No se pudo conectar a la base de datos.")
        return

    # First drop tables
    tablas = [
        "homologacion", "contenido", "revisar", "solicitud", "pago",
        "requisitos", "configurar", "asignatura", "programa", "usuario", "administrador"
    ]
    
    # Then drop sequences
    secuencias = [f"{tabla}_seq" for tabla in tablas]
    
    errores = []
    cursor = conexion.cursor()
    print("🔄 Eliminando tablas y secuencias existentes...")

    # Drop tables
    for tabla in tablas:
        try:
            cursor.execute(f"DROP TABLE {tabla} CASCADE CONSTRAINTS")
            print(f"✅ Tabla '{tabla}' eliminada.")
        except oracledb.DatabaseError as e:
            error, = e.args
            if error.code == 942:  # Table doesn't exist
                print(f"ℹ️ La tabla '{tabla}' no existe.")
            else:
                errores.append(f"{tabla}: {error.message}")

    # Drop sequences
    for secuencia in secuencias:
        try:
            cursor.execute(f"DROP SEQUENCE {secuencia}")
            print(f"✅ Secuencia '{secuencia}' eliminada.")
        except oracledb.DatabaseError as e:
            error, = e.args
            if error.code == 2289:  # Sequence doesn't exist
                print(f"ℹ️ La secuencia '{secuencia}' no existe.")
            else:
                errores.append(f"{secuencia}: {error.message}")

    cursor.close()
    conexion.close()

    if errores:
        print("⚠️ Errores al eliminar:")
        for e in errores:
            print("-", e)


def crear_tablas():
    conexion = obtener_conexion()
    if not conexion:
        print("❌ No se pudo conectar a la base de datos.")
        return

    sentencias = [
        ("administrador", """
            CREATE TABLE administrador (
                id_administrador NUMBER PRIMARY KEY,
                nombre VARCHAR2(50) NOT NULL,
                con_a VARCHAR2(100)
            )
        """),
        ("usuario", """
            CREATE TABLE usuario (
                id_usuario NUMBER PRIMARY KEY,
                nombre VARCHAR2(50) NOT NULL,
                con_u VARCHAR2(100),
                tipo VARCHAR2(100),
                name VARCHAR2(100)
            )
        """),
        ("programa", """
            CREATE TABLE programa (
                id_pro NUMBER PRIMARY KEY,
                nombre VARCHAR2(100),
                descripcion VARCHAR2(100),
                nro_semestres NUMBER,
                costo_ins NUMBER,
                costo_pro NUMBER
            )
        """),
        ("asignatura", """
            CREATE TABLE asignatura (
                id_as NUMBER,
                id_pro NUMBER,
                semestre NUMBER,
                nom VARCHAR2(100),
                descripcion VARCHAR2(200),
                PRIMARY KEY (id_as, id_pro),
                FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
            )
        """),
        ("configurar", """
            CREATE TABLE configurar (
                id_administrador NUMBER,
                id_pro NUMBER,
                PRIMARY KEY (id_pro, id_administrador),
                FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
                FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
            )
        """),
        ("requisitos", """
            CREATE TABLE requisitos (
                id_re NUMBER,
                id_pro NUMBER,
                tipo VARCHAR2(200),
                nom VARCHAR2(100),
                descripcion VARCHAR2(200),
                obligatorio VARCHAR2(100),
                PRIMARY KEY (id_re, id_pro),
                FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
            )
        """),
        ("solicitud", """
            CREATE TABLE solicitud (
                id_ins NUMBER PRIMARY KEY,
                id_pro NUMBER,
                id_usuario NUMBER,
                estado VARCHAR2(100),
                FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
                FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
                CONSTRAINT uq_solicitud UNIQUE (id_usuario, id_pro)
            )
        """),
        ("revisar", """
            CREATE TABLE revisar (
                id_administrador NUMBER,
                id_ins NUMBER,
                PRIMARY KEY (id_administrador, id_ins),
                FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins),
                FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
            )
        """),
        ("pago", """
            CREATE TABLE pago (
                id_pago NUMBER PRIMARY KEY,
                id_usuario NUMBER,
                id_ins NUMBER,
                monto NUMBER,
                estado_pago VARCHAR2(100),
                FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
                FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
            )
        """),
        ("contenido", """
            CREATE TABLE contenido (
                id_con NUMBER,
                id_ins NUMBER,
                info VARCHAR2(100),
                nom_con VARCHAR2(100),
                PRIMARY KEY (id_con, id_ins),
                FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
            )
        """),
        ("homologacion", """
            CREATE TABLE homologacion (
                id_ho NUMBER,
                id_ins NUMBER,
                justificacion VARCHAR2(100),
                nom_as VARCHAR2(100),
                estado_hom VARCHAR2(100),
                PRIMARY KEY (id_ho, id_ins),
                FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
            )
        """)
    ]

    errores = []
    cursor = conexion.cursor()
    print("➕ Creando nuevas tablas y secuencias...")

    for nombre, sentencia in sentencias:
        try:
            # Crear la tabla
            cursor.execute(sentencia)
            print(f"✅ Tabla '{nombre}' creada.")

            # Crear su secuencia con nombre nombretabla_seq
            secuencia_sql = f"CREATE SEQUENCE {nombre}_seq START WITH 1 INCREMENT BY 1"
            cursor.execute(secuencia_sql)
            print(f"🔁 Secuencia '{nombre}_seq' creada.")
        except oracledb.DatabaseError as e:
            error, = e.args
            errores.append(f"{nombre}: {error.message}")

    cursor.close()
    conexion.close()

    if errores:
        print("⚠️ Errores al crear tablas o secuencias:")
        for e in errores:
            print("-", e)
    else:
        print("🎉 ¡Todas las tablas y sus secuencias fueron creadas con éxito!")


def mostrar_tablas():
    conexion = obtener_conexion()
    if not conexion:
        print("❌ No se pudo conectar a la base de datos.")
        return

    cursor = conexion.cursor()
    cursor.execute("SELECT table_name FROM user_tables")
    tablas = cursor.fetchall()
    cursor.close()
    conexion.close()

    print("Tablas en la base de datos:")
    for tabla in tablas:
        print("-", tabla[0])

def crear_admin():
    conexion = obtener_conexion()
    if not conexion:
        print("❌ No se pudo conectar para crear admin")
        return
    
    cursor = conexion.cursor()
    try:
        # Verificar si ya existe
        cursor.execute("SELECT * FROM administrador WHERE nombre = 'Admin'")
        if cursor.fetchone():
            print("✅ Admin ya existe")
            return
        
        # Crear admin si no existe
        cursor.execute("""
            INSERT INTO administrador (id_administrador, nombre, con_a)
            VALUES (administrador_seq.NEXTVAL, 'admin', '123')
        """)
        conexion.commit()
        print("✅ Admin creado exitosamente")
        
    except Exception as e:
        print(f"❌ Error creando admin: {e}")
    finally:
        cursor.close()
        conexion.close()

# -------------------- Rutas del Frontend --------------------

@app.route("/")
def index():
    return render_template("uninorte.html")

@app.route('/obtener_homologaciones', methods=['GET'])
def obtener_homologaciones():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            SELECT homologacion.nom_as, homologacion.estado_hom
            FROM homologacion
            JOIN solicitud ON homologacion.id_ins = solicitud.id_ins
            WHERE solicitud.id_usuario=:id_usuario
        """, {'id_usuario': session.get('user_id')})

        filas = cursor.fetchall()
        homolos = []

        for fila in filas:
            nom_as, estado_hom= fila
            homolos.append({
                "nom_as": nom_as,
                "estado_hom": estado_hom,
            })

        return jsonify(homolos), 200

    except Exception as e:
        print("Error al obtener asignaturas:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route('/guardar_homologaciones', methods=['POST'])
def guardar_homologaciones():
    if not session.get('user_id'):
        return jsonify({'error': 'Debe iniciar sesión'}), 401

    data = request.get_json()
    homologaciones = data.get("homologaciones", [])  # 👈 corregido: plural
    justificacion = data.get("texto", "")

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    print("🔄 Guardando homologaciones...")
    
    try:
        if not homologaciones:
            print("⚠️ No se proporcionaron homologaciones.")
        cursor.execute("SELECT id_ins FROM solicitud WHERE id_usuario = :id", {'id': session['user_id']})
        propias = {str(fila[0]) for fila in cursor.fetchall()}
        if any(str(h['id_solicitud']) not in propias for h in homologaciones):
            return jsonify({'error': 'Solicitud no autorizada'}), 403
        for h in homologaciones:
            print(f"id_solicitud: {h['id_solicitud']}, nombre: {h['nombre']}, justificacion: {justificacion}")
            cursor.execute("""
                INSERT INTO homologacion (id_ho,id_ins,justificacion,nom_as,estado_hom)
                VALUES (homologacion_seq.NEXTVAL, :id_ins, :justificacion, :nom_as, 'Pendiente')
            """, {
                'id_ins': h['id_solicitud'],
                'justificacion': justificacion,
                'nom_as': h['nombre']
            })
        conexion.commit()

        return jsonify({'mensaje': 'homologacion guardada'}), 200

    except Exception as e:
        conexion.rollback()
        print("❌ Error:", e)
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conexion.close()


@app.route('/obtener_materias', methods=['GET'])
def obtener_materias():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            SELECT asignatura.nom, solicitud.id_ins
            FROM asignatura
            JOIN solicitud ON asignatura.id_pro = solicitud.id_pro
            WHERE solicitud.estado = 'Aprobada'
            AND solicitud.id_usuario=:id_usuario
        """, {'id_usuario': session.get('user_id')})

        filas = cursor.fetchall()
        asignaturas = []

        for fila in filas:
            asignatura_nom, id_solicitud= fila
            asignaturas.append({
                "nombre": asignatura_nom,
                "id_solicitud": id_solicitud,
            })

        return jsonify(asignaturas), 200

    except Exception as e:
        print("Error al obtener asignaturas:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route("/solicitudes_usuario")
def solicitudes_usuario():
    if not session.get('user_id'):
        return jsonify([])

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT p.nombre, pg.estado_pago
        FROM solicitud s
        JOIN programa p ON s.id_pro = p.id_pro
        LEFT JOIN pago pg ON pg.id_ins = s.id_ins
        WHERE s.id_usuario = :id
    """, {"id": session.get('user_id')})
    
    resultado = cursor.fetchall()
    cursor.close()
    conexion.close()

    solicitudes = [{"nombrePrograma": row[0], "pagado": row[1] == 'Pagado'} for row in resultado]
    return jsonify(solicitudes)

# AQUI COMIENZA LO DEL FORMULARIO
@app.route('/requisitos_programa/<nombre_programa>')
def requisitos_programa(nombre_programa):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT r.nom, r.obligatorio, r.tipo, r.descripcion, r.id_pro, r.id_re
        FROM requisitos r
        JOIN programa p ON r.id_pro = p.id_pro
        WHERE p.nombre = :nombre_programa
    """, {"nombre_programa": nombre_programa})

    resultado = cursor.fetchall()

    if resultado:
        # Si hay datos reales en BD
        requisitos = [{"nombre": row[0], "obligatorio": row[1], "tipo": row[2], "descripcion": row[3], "id_pro": row[4], "id_re": row[5]} for row in resultado]
    else:
        # Si no existen requisitos reales, usar simulador o vacío
        if nombre_programa == "Programa Simulado":
            requisitos = [
                {"nombre": "Número de documento", "obligatorio": True},
                {"nombre": "Ciudad de residencia", "obligatorio": False},
                {"nombre": "Correo electrónico", "obligatorio": True}
            ]
        else:
            requisitos = []  # O podrías poner un mensaje de "no existen requisitos"

    cursor.close()
    conexion.close()

    return jsonify(requisitos)


# AGREGAR LOS DATOS QUE INGRESE LA PERSONA EN EL FORMULARIO
@app.route("/formulario", methods=["GET", "POST"])
def formulario():
    tipo_usuario = request.args.get('tipo_usuario')
    print("🔄 Iniciando el formulario...")
    print("Usuario actual:", session.get('user_id'))
    if request.method == "POST":
        nombre = request.form.get("name")
        id_programa = request.form.get("programa_id")  # ID del programa seleccionado
        cant_requ_inf = request.form.get("cant_requ_inf")

        if not nombre:
            return render_template(
                "formulario.html",
                nombre="",
                error="Nombre es obligatorio"
            )

        # Guardar en la base de datos
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        print(f"🔄 Guardando datos de usuario {session.get('user_id')} con nombre {nombre}")
        try:
            cursor.execute("""
                UPDATE usuario
                SET name = :name
                WHERE id_usuario = :id
            """, {
                "name": nombre,
                "id": session.get('user_id')
            })

            conexion.commit()

            '''for req in request.form:
                if req.startswith("requisito_"):
                    id_requisito = req.split("_")[1]
                    nuevo_valor = request.form[req]

            cursor.execute("""
                UPDATE requisitos
                SET descripcion = :valor
                WHERE id_usuario = :id_usuario AND id_requisito = :id_requisito
            """, {
                "valor": valor,
                "id_usuario": session.get('user_id'),
                "id_requisito": id_requisito
            })'''

        except Exception as e:
            print("Error guardando en la base de datos:", e)
            cursor.close()
            conexion.close()
            return render_template(
                "formulario.html",
                nombre=nombre,
                error="Error guardando los datos"
            )
        cursor.close()
        conexion.close()

        # CAMBIO IMPORTANTE AQUÍ: Devuelve un mensaje de éxito en lugar de redirigir
        # si quieres que el botón "Anexar Documentos" se muestre en la misma página.
        return jsonify({"status": "success", "message": "Datos guardados exitosamente."})
        # Si aún necesitas una redirección en algunos casos, agregarías lógica aquí
        # return redirect(url_for("index")) # SOLO si quieres redirigir

    # --- Aquí va el GET: obtener nombre desde BD ---
    nombre = ""
    if session.get('user_id'):
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("SELECT nombre FROM usuario WHERE id_usuario = :id", {"id": session.get('user_id')})
        resultado = cursor.fetchone()
        cursor.close()
        conexion.close()

        if resultado:
            nombre = resultado[0] if resultado[0] else ""


    # Obtener programas
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM programa")
    resultado = cursor.fetchall()
    programas = []
    for row in resultado:
        programas.append({
            "id_pro": row[0],
            "nombre": row[1],
            "descripcion": row[2],
            "nro_semestres": row[3],
            "costo_ins": row[4],
            "costo_pro": row[5]
        })
    cursor.close()
    conexion.close()

    return render_template("formulario.html", nombre=nombre, programas=programas, tipo_usuario=tipo_usuario)

# AQUI TERMINA 


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conexion = obtener_conexion()
        if not conexion:
            print("❌ No se pudo conectar a la base de datos.")
            return render_template('login.html')
        
        cursor = conexion.cursor()
        tipo_formulario = request.form.get('form_type')

        if tipo_formulario == 'login':
            usuario = request.form['usuario']
            contrasena = request.form['contrasena']

            cursor.execute("SELECT id_usuario, nombre, con_u, tipo FROM usuario WHERE nombre = :nombre1", {"nombre1": usuario})
            resultado = cursor.fetchone()

            if resultado:

                if resultado[2] != contrasena:
                    print("❌ Contraseña incorrecta para el usuario:", usuario)
                    cursor.close()
                    conexion.close()
                    return render_template('login.html', mensaje_error="Contraseña incorrecta", active_form='login')

                # Si todo está bien, guardar los datos en persona
                session['user_id'] = resultado[0]

                print("✅ Login con:", usuario, contrasena)
                cursor.close()
                conexion.close()
                if resultado[3] == 'Transferencia':
                    conexion = obtener_conexion()
                    cursor = conexion.cursor()
                    cursor.execute("SELECT * FROM programa")
                    resultado = cursor.fetchall()
                    programas = []
                    for row in resultado:
                        programas.append({
                            "id_pro": row[0],
                            "nombre": row[1],
                            "descripcion": row[2],
                            "nro_semestres": row[3],
                            "costo_ins": row[4],
                            "costo_pro": row[5]
                        })
                    cursor.close()
                    conexion.close()
                    return render_template('formulario.html', tipo_usuario='Transferencia', programas=programas)
                else:
                    return redirect('/formulario')# ✅ Redirige a formulario solo si fue exitoso
            else:
                print("❌ Usuario no encontrado:", usuario)
                cursor.close()
                conexion.close()
                return render_template('login.html', mensaje_error="Usuario no encontrado", active_form='login')

        elif tipo_formulario == 'register':
            nuevo_usuario = request.form['usuario1']
            cursor.execute("SELECT * FROM usuario WHERE nombre = :nombre1", {"nombre1": nuevo_usuario})
            resultado = cursor.fetchone()

            if resultado:
                print("⚠ Usuario ya existe:", nuevo_usuario)
                cursor.close()
                conexion.close()
                return render_template('login.html', mensaje="El usuario ya existe", active_form='register')

            nueva_contrasena = request.form['contrasena1']
            nuevo_tipo = request.form['graduation_place']
            cursor.execute("""
                INSERT INTO usuario (id_usuario, nombre, con_u, tipo)
                VALUES (usuario_seq.NEXTVAL, :nombre, :contrasena, :tipo)
            """, {
                "nombre": nuevo_usuario,
                "contrasena": nueva_contrasena,
                "tipo": nuevo_tipo
            })
            conexion.commit()

            # Obtener el usuario insertado
            cursor.execute("SELECT id_usuario, nombre, con_u, tipo FROM usuario WHERE nombre = :nombre1", {"nombre1": nuevo_usuario})
            resultado = cursor.fetchone()
            if resultado:
                session['user_id'] = resultado[0]
                print("✅ Registro con:", resultado[1])
                cursor.close()
                conexion.close()
                return render_template('login.html')  # También redirige si el registro fue exitoso

    # GET request o caso por defecto
    return render_template('login.html')

@app.route('/administrador/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        conexion = obtener_conexion()
        if not conexion:
            print("❌ No se pudo conectar a la base de datos.")
            return render_template('Administrador/login.html', 
                                 error="Error de conexión a la base de datos")
        
        cursor = conexion.cursor()
        try:
            usuario = request.form['usuario']
            contrasena = request.form['contrasena']
            
            # Consulta que incluye la contraseña
            cursor.execute("""
                SELECT id_administrador, nombre, con_a 
                FROM administrador 
                WHERE nombre = :nombre AND con_a = :contrasena
            """, {"nombre": usuario, "contrasena": contrasena})
            
            resultado = cursor.fetchone()
            
            if resultado:
                session['admin_id'] = resultado[0]
                session['admin_nombre'] = resultado[1]
                print(f"✅ Login exitoso como administrador: {resultado[1]}")
                return redirect('/administrador/dashboard')  # Redirige al dashboard
            else:
                print("❌ Credenciales incorrectas para:", usuario)
                return render_template('Administrador/login.html', 
                                    error="Usuario o contraseña incorrectos",
                                    usuario_ingresado=usuario)  # Mantiene el usuario ingresado
                
        except Exception as e:
            print(f"Error en login: {e}")
            return render_template('Administrador/login.html', 
                               error="Error en el sistema. Intente nuevamente.")
        finally:
            cursor.close()
            conexion.close()
    
    # GET request
    return render_template('Administrador/login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/administrador/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_nombre', None)
    return redirect('/')

@app.route('/administrador/dashboard')
def dashboard():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    return render_template('Administrador/dashboard.html', admin={'nombre': session.get('admin_nombre')}, active_page='dashboard')

@app.route('/administrador/solicitudes')
def admin_solicitudes():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/solicitudes.html', active_page='solicitudes', error="Error de conexión")
    
    cursor = conexion.cursor()
    try:
        # Consulta para obtener solicitudes con información de usuario
        cursor.execute("""
            SELECT s.id_ins, u.tipo, s.estado
            FROM solicitud s
            JOIN usuario u ON s.id_usuario = u.id_usuario
            ORDER BY s.id_ins ASC
        """)
        solicitudes = cursor.fetchall()
        
        return render_template('Administrador/solicitudes.html', 
                            solicitudes=solicitudes,
                            admin={'nombre': session.get('admin_nombre')},
                            active_page='solicitudes')
    except Exception as e:
        print(f"Error obteniendo solicitudes: {e}")
        return render_template('Administrador/solicitudes.html', 
                                active_page='solicitudes', 
                                error="Error al cargar solicitudes")
    finally:
        cursor.close()
        conexion.close()

@app.route('/actualizar-estado/<int:id_solicitud>', methods=['POST'])
def actualizar_estado(id_solicitud):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    nuevo_estado = request.form.get('estado')
    if nuevo_estado not in ['Aprobada', 'rechazada']:
        return "Estado inválido", 400
    
    conexion = obtener_conexion()
    if not conexion:
        return "Error de conexión", 500
    
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            UPDATE solicitud 
            SET estado = :estado
            WHERE id_ins = :id_ins
        """, {"estado": nuevo_estado, "id_ins": id_solicitud})
        conexion.commit()
        return redirect('/administrador/solicitudes')  # Cambia esta línea
    except Exception as e:
        print(f"Error actualizando estado: {e}")
        return "Error al actualizar", 500
    finally:
        cursor.close()
        conexion.close()

@app.route('/administrador/programas')
def admin_programas():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/programas.html',
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error de conexión")
    
    try:
        cursor = conexion.cursor()
        # Consulta para obtener todos los programas
        cursor.execute("""
            SELECT id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro
            FROM programa
            ORDER BY id_pro
        """)
        programas = cursor.fetchall()
        
        return render_template('Administrador/programas.html',
                            programas=programas,
                            admin={'nombre': session.get('admin_nombre')},
                            active_page='programas')
    except Exception as e:
        print(f"Error obteniendo programas: {e}")
        return render_template('Administrador/programas.html', 
                               admin={'nombre': session.get('admin_nombre')},
                            error="Error al cargar programas")
    finally:
        if 'cursor' in locals(): cursor.close()
        if conexion: conexion.close()

@app.route('/administrador/programas/nuevo')
def nuevo_programa():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    return render_template('Administrador/formulario-programas.html', accion="Nuevo", admin={'nombre': session.get('admin_nombre')})

@app.route('/administrador/programas/editar/<int:id_programa>')
def editar_programa(id_programa):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        # Obtener datos del programa (SOLO CAMPOS DE PROGRAMA)
        cursor.execute("""
            SELECT id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro
            FROM programa
            WHERE id_pro = :id_pro
        """, {"id_pro": id_programa})
        programa = cursor.fetchone()
        
        if not programa:
            return "Programa no encontrado", 404
        
        # Obtener requisitos del programa (CONSULTA SEPARADA)
        cursor.execute("""
            SELECT id_re, id_pro, tipo, nom, descripcion, obligatorio
            FROM requisitos
            WHERE id_pro = :id_pro
            ORDER BY id_re
        """, {"id_pro": id_programa})
        requisitos_programa = cursor.fetchall()
            
        return render_template('Administrador/formulario-programas.html', 
                            programa=programa,
                            requisitos_programa=requisitos_programa,
                            accion="Editar",
                            admin={'nombre': session.get('admin_nombre')})
    except Exception as e:
        print(f"Error al obtener datos del programa: {e}")
        return render_template('Administrador/formulario-programas.html',
                            error="Error al cargar el programa",
                            admin={'nombre': session.get('admin_nombre')})
    finally:
        cursor.close()
        conexion.close()

@app.route('/administrador/programas/eliminar/<int:id_programa>', methods=['POST'])
def eliminar_programa(id_programa):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        params = {"id_pro": id_programa}
        cursor.execute("SELECT COUNT(*) FROM solicitud WHERE id_pro = :id_pro", params)
        if cursor.fetchone()[0]:
            return "No se puede eliminar el programa porque tiene solicitudes asociadas", 409
        for tabla in ("asignatura", "configurar", "requisitos", "programa"):
            cursor.execute(f"DELETE FROM {tabla} WHERE id_pro = :id_pro", params)
        conexion.commit()
        return redirect('/administrador/programas')
    except Exception as e:
        print(f"Error eliminando programa: {e}")
        conexion.rollback()
        return "No se pudo eliminar el programa (puede tener relaciones)", 500
    finally:
        cursor.close()
        conexion.close()

@app.route('/administrador/programas/guardar', methods=['POST'])
def guardar_programa():
    if not session.get('admin_id'):
        return jsonify({"success": False, "message": "Acceso no autorizado"}), 401

    try:
        # Manejo especial para ID en nuevos programas
        id_pro = request.form.get('id_pro')
        if not id_pro and 'es_nuevo' in request.form:
            return jsonify({
                "success": False,
                "message": "El ID del programa es requerido"
            }), 400
        
        try:
            id_pro_int = int(id_pro) if id_pro else None
        except ValueError:
            return jsonify({
                "success": False,
                "message": "El ID del programa debe ser un número válido"
            }), 400
        
        # Obtener datos del formulario
        datos_programa = {
            "id_pro": int(request.form['id_pro']),
            "nombre": request.form['nombre'].strip(),
            "descripcion": request.form['descripcion'].strip(),
            "nro_semestres": int(request.form['nro_semestres']),
            "costo_ins": float(request.form['costo_ins']),
            "costo_pro": float(request.form['costo_pro'])
        }
        conexion = obtener_conexion()
        cursor = conexion.cursor()
                # Verificación de ID existente para nuevos programas
        if 'es_nuevo' in request.form:
            if not datos_programa["id_pro"] or datos_programa["id_pro"] <= 0:
                return jsonify({
                    "success": False,
                    "message": "El ID del programa debe ser un número positivo"
                }), 400

            cursor.execute("SELECT 1 FROM programa WHERE id_pro = :id_pro", 
                         {"id_pro": datos_programa["id_pro"]})
            if cursor.fetchone():
                return jsonify({
                    "success": False,
                    "message": f"El ID {datos_programa['id_pro']} ya existe"
                }), 400

        # Obtener requisitos del formulario
        requisitos = []
        if 'requisito_nombre[]' in request.form:
            nombres = request.form.getlist('requisito_nombre[]')
            descripciones = request.form.getlist('requisito_descripcion[]')
            obligatorios = request.form.getlist('requisito_obligatorio[]')
            tipos = request.form.getlist('requisito_tipo[]')
            ids = request.form.getlist('requisito_id[]')
            
            for i in range(len(nombres)):
                requisitos.append({
                    "id": ids[i],
                    "tipo": tipos[i],
                    "nombre": nombres[i].strip(),
                    "descripcion": descripciones[i].strip(),
                    "obligatorio": obligatorios[i]
                })

        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # ========== VALIDACIONES NUEVAS ==========
        # 1. Verificar si es creación (no existe el ID) o edición (existe el ID)
        cursor.execute("SELECT 1 FROM programa WHERE id_pro = :id_pro", 
                      {"id_pro": datos_programa["id_pro"]})
        existe = cursor.fetchone()

        # 2. Validación para NUEVO programa (no debe existir el ID)
        if not existe and 'es_nuevo' not in request.form:
            return jsonify({
                "success": False,
                "message": f"El ID {datos_programa['id_pro']} no existe (modo edición)"
            }), 400

        # 3. Validación para ID duplicado en CREACIÓN
        if not existe and 'es_nuevo' in request.form:
            cursor.execute("SELECT 1 FROM programa WHERE id_pro = :id_pro", 
                         {"id_pro": datos_programa["id_pro"]})
            if cursor.fetchone():
                return jsonify({
                    "success": False,
                    "message": f"El ID {datos_programa['id_pro']} ya existe"
                }), 400

        # 4. Validación para NOMBRE duplicado (excluyendo el programa actual)
        cursor.execute("""
            SELECT id_pro, nombre FROM programa 
            WHERE UPPER(nombre) = UPPER(:nombre) 
            AND id_pro != :id_pro
        """, {
            "nombre": datos_programa["nombre"],
            "id_pro": datos_programa["id_pro"]
        })
        programa_con_mismo_nombre = cursor.fetchone()
        
        if programa_con_mismo_nombre:
            return jsonify({
                "success": False,
                "message": f"Ya existe un programa con el nombre '{datos_programa['nombre']}' (ID: {programa_con_mismo_nombre[0]})"
            }), 400
        # ========== FIN VALIDACIONES ==========

        # Lógica original de guardado
        if existe:
            # Actualizar programa existente
            cursor.execute("""
                UPDATE programa SET
                    nombre = :nombre,
                    descripcion = :descripcion,
                    nro_semestres = :nro_semestres,
                    costo_ins = :costo_ins,
                    costo_pro = :costo_pro
                WHERE id_pro = :id_pro
            """, datos_programa)
            
            # Eliminar requisitos antiguos
            cursor.execute("DELETE FROM requisitos WHERE id_pro = :id_pro", 
                         {"id_pro": datos_programa["id_pro"]})
        else:
            # Crear nuevo programa
            cursor.execute("""
                INSERT INTO programa 
                VALUES (
                    :id_pro, :nombre, :descripcion, 
                    :nro_semestres, :costo_ins, :costo_pro
                )
            """, datos_programa)

        # Guardar requisitos
        for req in requisitos:
            cursor.execute("""
                INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
                VALUES (
                    requisitos_seq.NEXTVAL, 
                    :id_pro, 
                    :tipo,
                    :nombre, 
                    :descripcion, 
                    :obligatorio
                )
            """, {
                "id_pro": datos_programa["id_pro"],
                "tipo": req["tipo"],
                "nombre": req["nombre"],
                "descripcion": req["descripcion"],
                "obligatorio": req["obligatorio"]
            })

        conexion.commit()
        return jsonify({
            "success": True,
            "message": "Programa guardado exitosamente",
            "redirect": "/administrador/programas"
        })

    except Exception as e:
        print(f"Error: {e}")
        if 'conexion' in locals():
            conexion.rollback()
        return jsonify({
            "success": False,
            "message": f"Error en el servidor: {str(e)}"
        }), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conexion' in locals(): conexion.close()

@app.route('/guardar_requisitos', methods=['POST'])
def guardar_requisitos():
    if not session.get('user_id'):
        return jsonify({'error': 'Debe iniciar sesión'}), 401

    data = request.get_json()
    requisitos = data.get("requisitos", [])
    nombre_programa = data.get("nombrePrograma")
    datos_formulario = data.get("datosFormulario", {})
    duplicada = {'error': 'Ya existe una solicitud para este programa'}

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:

        cursor.execute("SELECT id_pro FROM programa WHERE nombre = :nombre_programa", 
                      {"nombre_programa": nombre_programa})
        prog = cursor.fetchone()
        if not prog:
            return jsonify({'error': 'Programa no encontrado'}), 404

        ids = {'id_pro': prog[0], 'id_usuario': session['user_id']}
        cursor.execute("SELECT 1 FROM solicitud WHERE id_pro = :id_pro AND id_usuario = :id_usuario", ids)
        if cursor.fetchone():
            return jsonify(duplicada), 409

        # 1. Insertar la solicitud
        id_var = cursor.var(oracledb.NUMBER)
        cursor.execute("""
            INSERT INTO solicitud (id_ins, id_pro, id_usuario, estado)
            VALUES (solicitud_seq.NEXTVAL, :id_pro, :id_usuario, 'Pendiente')
            RETURNING id_ins INTO :id_ins
        """, {**ids, 'id_ins': id_var})
        id_ins = int(id_var.getvalue()[0])
        print("ID de la solicitud creada:", id_ins)

        # 2. Insertar cada requisito en la tabla contenido
        #NOTA falta hacer que lo que el usuario ingrese en el formulario se guarde en la tabla contenido en la columna info
        print("Requisitos recibidos:", requisitos)

        for req in requisitos:
            if req['tipo'] == "info personal":
                print("Insertando (IP):", req)
                campo = f"requisito_{req['id_re']}"  # Ajusta si es id_re en lugar de id_pro
                nueva_descripcion = datos_formulario.get(campo)
                print(f"Descripción nueva:", nueva_descripcion)
                #print(f"ID del requisito:", req['id_re'])
                print(f"campo: {campo}")
                info = nueva_descripcion or req.get('info', 'Sin descripción')
                cursor.execute("""
                    INSERT INTO contenido (id_con, id_ins, info, nom_con)
                    VALUES (contenido_seq.NEXTVAL, :id_ins, :info, :nom_con)
                """, {
                    'id_ins': id_ins,
                    'info': info,
                    'nom_con': req['nom_con']
                })
            elif req['tipo'] == "documento":
                print("Insertando (D):", req)
                archivo = req.get('archivo_usuario', '')
                print("Archivo doc:", archivo)
                info = archivo or req.get('info', 'Sin descripción')
                cursor.execute("""
                    INSERT INTO contenido (id_con, id_ins, info, nom_con)
                    VALUES (contenido_seq.NEXTVAL, :id_ins, :info, :nom_con)
                """, {
                    'id_ins': id_ins,
                    'info': info,
                    'nom_con': req['nom_con']
                })

        # 3. Crear el pago correspondiente
        cursor.execute("""
            INSERT INTO pago (id_pago, id_usuario, id_ins, monto, estado_pago)
            VALUES (pago_seq.NEXTVAL, :id_usuario, :id_ins, 140800, 'Pendiente')
        """, {
            'id_usuario': session.get('user_id'),
            'id_ins': id_ins
        })
        conexion.commit()

        
        return jsonify({'mensaje': 'Solicitud y requisitos guardados', 'id_solicitud': id_ins}), 200

    except Exception as e:
        conexion.rollback()
        print("Error:", e)
        # Dos envíos simultáneos: la restricción de la base de datos frena el segundo
        if 'UQ_SOLICITUD' in str(e):
            return jsonify(duplicada), 409
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route('/obtener_pagos', methods=['GET'])
def obtener_pagos():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            SELECT pg.id_pago, pg.id_usuario, pg.id_ins, pg.monto, pg.estado_pago, p.nombre
            FROM solicitud s
            JOIN programa p ON s.id_pro = p.id_pro
            JOIN pago pg ON pg.id_ins = s.id_ins
            WHERE s.id_usuario = :id_usuario
        """, {'id_usuario': session.get('user_id')})

        filas = cursor.fetchall()
        pagos = []

        for fila in filas:
            pg_id_pago, pg_id_usuario, pg_id_ins, pg_monto, pg_estado_pago, nombre_programa= fila
            pagos.append({
                "id": pg_id_pago,
                "id_usuario": pg_id_usuario,
                "id_ins": pg_id_ins,
                "monto": pg_monto,
                "estado_pago": pg_estado_pago,
                "pagado": False if pg_estado_pago == "Pendiente" else True,
                "nombrePrograma": nombre_programa
            })

        return jsonify(pagos), 200

    except Exception as e:
        print("Error al obtener pagos:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route('/confirmar_pago', methods=['POST'])
def confirmar_pago():
    if not session.get('user_id'):
        return jsonify({'error': 'Debe iniciar sesión'}), 401

    try:
        data = request.get_json()
        id_formulario = data.get('id')
        print("1 Confirmando pago para la solicitud ID:", id_formulario)

        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("""
            UPDATE pago
            SET estado_pago = 'Pagado'
            WHERE id_pago = :id_pago AND id_usuario = :id_usuario
        """, {'id_pago': id_formulario, 'id_usuario': session['user_id']})
        if cursor.rowcount == 0:
            return jsonify({'error': 'Pago no encontrado'}), 404
        conexion.commit()
        print("2 Confirmación completada para la solicitud ID:", id_formulario)

        return jsonify({"mensaje": "Pago confirmado correctamente"}), 200

    except Exception as e:
        print("❌ Error al confirmar el pago:", str(e))
        return jsonify({"error": "Error al confirmar el pago", "detalle": str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route('/obtener_solicitudes', methods=['GET'])
def obtener_solicitudes():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            SELECT s.id_ins, s.id_pro, s.id_usuario, s.estado, p.nombre
            FROM solicitud s
            JOIN programa p ON s.id_pro = p.id_pro
            JOIN pago pg ON pg.id_ins = s.id_ins
            WHERE s.id_usuario = :id_usuario
            AND pg.estado_pago = 'Pagado'
        """, {'id_usuario': session.get('user_id')})

        filas = cursor.fetchall()
        solicitudes = []

        for fila in filas:
            id_ins, id_pro, id_usuario, estado, nombre_programa= fila
            solicitudes.append({
                "id": id_ins,
                "id_pro": id_pro,
                "id_usuario": id_usuario,
                "estado": estado,
                "nombrePrograma": nombre_programa
            })

        return jsonify(solicitudes), 200

    except Exception as e:
        print("Error al obtener solicitudes:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conexion.close()

@app.route('/verificar_solicitud')
def verificar_solicitud():
    nombre_programa = request.args.get("programa")
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("SELECT id_pro FROM programa WHERE nombre = :nombre_programa", 
                      {"nombre_programa": nombre_programa})
        prog = cursor.fetchone()
        if not prog:
            return jsonify({'existe': False})

        cursor.execute("""
            SELECT 1 FROM solicitud 
            WHERE id_pro = :id_pro AND id_usuario = :id_usuario
        """, {
            'id_pro': prog[0],
            'id_usuario': session.get('user_id') 
        })
        resultado = cursor.fetchone()
        return jsonify({'existe': resultado is not None})

    except Exception as e:
        print("Error:", e)
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conexion.close()



@app.route('/administrador/asignaturas/eliminar/<int:id_asignatura>/<int:id_programa>', methods=['POST'])
def eliminar_asignatura(id_asignatura, id_programa):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            DELETE FROM asignatura
            WHERE id_as = :id_as AND id_pro = :id_pro
        """, {"id_as": id_asignatura, "id_pro": id_programa})
        conexion.commit()
        return redirect('/administrador/asignaturas')
    except Exception as e:
        print(f"Error eliminando asignatura: {e}")
        conexion.rollback()
        return "No se pudo eliminar la asignatura (puede tener relaciones)", 500
    finally:
        cursor.close()
        conexion.close()

@app.route('/administrador/asignaturas/guardar', methods=['POST'])
def guardar_asignatura():
    if not session.get('admin_id'):
        return jsonify({"success": False, "message": "Acceso no autorizado"}), 401
    
    try:
        # Obtener datos del formulario
        id_as = request.form.get('id_as')
        id_pro = request.form.get('id_pro')
        semestre = request.form.get('semestre')
        nombre = request.form.get('nombre')  # <-- Nombre de la asignatura
        descripcion = request.form.get('descripcion')
        
        # Validaciones básicas
        if not all([id_pro, semestre, nombre]):  # <-- Incluir nombre en validación
            return jsonify({"success": False, "message": "Todos los campos son obligatorios"}), 400
        
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        if request.form.get('es_nuevo'):
            # Verificar si ya existe la asignatura con el mismo nombre en este programa
            cursor.execute("""
                SELECT 1 FROM asignatura 
                WHERE id_pro = :id_pro AND UPPER(nom) = UPPER(:nombre)
                AND (:id_as IS NULL OR id_as != :id_as)
            """, {"id_pro": id_pro, "nombre": nombre, "id_as": id_as})
            
            if cursor.fetchone():
                return jsonify({
                    "success": False,
                    "message": "Ya existe una asignatura con este nombre en el programa seleccionado"
                }), 400
            
            # Insertar nueva asignatura incluyendo el nombre
            id_var = cursor.var(oracledb.NUMBER)
            cursor.execute("""
                INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
                VALUES (asignatura_seq.NEXTVAL, :id_pro, :semestre, :nombre, :descripcion)
                RETURNING id_as INTO :id_as
            """, {
                "id_pro": id_pro,
                "semestre": semestre,
                "nombre": nombre,  # <-- Incluir nombre
                "descripcion": descripcion,
                "id_as": id_var
            })
            
            id_as = id_var.getvalue()[0]
        else:
            # Actualizar asignatura existente incluyendo el nombre
            cursor.execute("""
                UPDATE asignatura SET
                    id_pro = :id_pro,
                    semestre = :semestre,
                    nom = :nombre,
                    descripcion = :descripcion
                WHERE id_as = :id_as AND id_pro = :id_pro_orig
            """, {
                "id_as": id_as,
                "id_pro_orig": request.form.get('id_pro_orig'),
                "id_pro": id_pro,
                "semestre": semestre,
                "nombre": nombre,  # <-- Incluir nombre
                "descripcion": descripcion
            })
            if cursor.rowcount == 0:
                return jsonify({"success": False, "message": "Asignatura no encontrada"}), 404
        
        conexion.commit()
        return jsonify({
            "success": True,
            "message": "Asignatura guardada exitosamente",
            "redirect": "/administrador/asignaturas"
        })
        
    except Exception as e:
        print(f"Error: {e}")
        if 'conexion' in locals():
            conexion.rollback()
        return jsonify({
            "success": False,
            "message": f"Error en el servidor: {str(e)}"
        }), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conexion' in locals(): conexion.close()

@app.route('/administrador/asignaturas/editar/<int:id_asignatura>/<int:id_programa>')
def editar_asignatura(id_asignatura, id_programa):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/formulario-asignaturas.html', 
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error de conexión")
    
    try:
        cursor = conexion.cursor()
        # Obtener datos de la asignatura
        cursor.execute("""
            SELECT id_as, id_pro, semestre, nom, descripcion
            FROM asignatura
            WHERE id_as = :id_as AND id_pro = :id_pro
        """, {"id_as": id_asignatura, "id_pro": id_programa})
        asignatura = cursor.fetchone()
        
        if not asignatura:
            return render_template('Administrador/formulario-asignaturas.html',
                                admin={'nombre': session.get('admin_nombre')},
                                error="Asignatura no encontrada")
        
        # Obtener lista de programas
        cursor.execute("SELECT id_pro, nombre FROM programa ORDER BY nombre")
        programas = cursor.fetchall()
        
        return render_template('Administrador/formulario-asignaturas.html',
                            asignatura=asignatura,
                            programas=programas,
                            accion="Editar",
                            admin={'nombre': session.get('admin_nombre')})
    except Exception as e:
        print(f"Error: {e}")
        return render_template('Administrador/formulario-asignaturas.html',
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error al cargar asignatura")
    finally:
        if 'cursor' in locals(): cursor.close()
        if conexion: conexion.close()

@app.route('/administrador/asignaturas/nuevo')
def nueva_asignatura():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/formulario-asignaturas.html', 
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error de conexión")
    
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT id_pro, nombre FROM programa ORDER BY nombre")
        programas = cursor.fetchall()
        
        return render_template('Administrador/formulario-asignaturas.html',
                            accion="Nuevo",
                            programas=programas,
                            admin={'nombre': session.get('admin_nombre')})
    except Exception as e:
        print(f"Error: {e}")
        return render_template('Administrador/formulario-asignaturas.html',
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error al cargar programas")
    finally:
        if 'cursor' in locals(): cursor.close()
        if conexion: conexion.close()

@app.route('/administrador/asignaturas')
def admin_asignaturas():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/asignaturas.html',
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error de conexión")
    
    try:
        cursor = conexion.cursor()
        # Consulta para obtener todas las asignaturas con nombre de programa
        cursor.execute("""
            SELECT a.id_as, a.id_pro, p.nombre as programa, a.semestre, a.nom, a.descripcion
            FROM asignatura a
            JOIN programa p ON a.id_pro = p.id_pro
            ORDER BY p.nombre, a.semestre, a.nom
        """)
        asignaturas = cursor.fetchall()
        
        # Obtener programas para el select
        cursor.execute("SELECT id_pro, nombre FROM programa ORDER BY nombre")
        programas = cursor.fetchall()
        
        return render_template('Administrador/asignaturas.html',
                            asignaturas=asignaturas,
                            programas=programas,
                            admin={'nombre': session.get('admin_nombre')},
                            active_page='asignaturas')
    except Exception as e:
        print(f"Error obteniendo asignaturas: {e}")
        return render_template('Administrador/asignaturas.html', 
                               admin={'nombre': session.get('admin_nombre')},
                            error="Error al cargar asignaturas")
    finally:
        if 'cursor' in locals(): cursor.close()
        if conexion: conexion.close()

@app.route('/actualizar-estado-homologacion/<int:id_homologacion>', methods=['POST'])
def actualizar_estado_homologacion(id_homologacion):
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    nuevo_estado = request.form.get('estado')
    if nuevo_estado not in ['aprobada', 'rechazada']:
        return "Estado inválido", 400
    
    conexion = obtener_conexion()
    if not conexion:
        return "Error de conexión", 500
    
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            UPDATE homologacion 
            SET estado_hom = :estado
            WHERE id_ho = :id_ho
        """, {"estado": nuevo_estado, "id_ho": id_homologacion})
        conexion.commit()
        return redirect('/administrador/homologaciones')
    except Exception as e:
        print(f"Error actualizando estado de homologación: {e}")
        return "Error al actualizar", 500
    finally:
        cursor.close()
        conexion.close()

@app.route('/administrador/homologaciones')
def admin_homologaciones():
    if not session.get('admin_id'):
        return redirect('/administrador/login')
    
    conexion = obtener_conexion()
    if not conexion:
        return render_template('Administrador/homologaciones.html', 
                            admin={'nombre': session.get('admin_nombre')},
                            error="Error de conexión")
    
    try:
        cursor = conexion.cursor()
        # Consulta actualizada para incluir comentarios
        cursor.execute("""
            SELECT h.id_ho, h.id_ins, h.nom_as, h.estado_hom, h.justificacion
            FROM homologacion h
            ORDER BY h.id_ho ASC
        """)
        homologaciones_db = cursor.fetchall()
        
        homologaciones = []
        for row in homologaciones_db:
            homologaciones.append({
                "id_ho": row[0],
                "id_ins": row[1],
                "nom_as": row[2],
                "estado_hom": row[3],
                "justificacion": row[4]  # Esto será la columna de comentarios
            })
        
        return render_template('Administrador/homologaciones.html',
                            homologaciones=homologaciones,
                            admin={'nombre': session.get('admin_nombre')},
                            active_page='homologaciones')
    except Exception as e:
        print(f"Error obteniendo homologaciones: {e}")
        return render_template('Administrador/homologaciones.html', 
                               admin={'nombre': session.get('admin_nombre')},
                            error="Error al cargar homologaciones")
    finally:
        if 'cursor' in locals(): cursor.close()
        if conexion: conexion.close()

@app.route("/ingresar")
def ingresar():
    return render_template("ingresar.html")

@app.route("/programas")
def programas():
    return render_template("programas.html")

@app.route('/bachillerato')
def bachillerato():
    return render_template('bachillerato.html')

# -------------------- Inicio del servidor --------------------

if __name__ == "__main__":
    

    app.run(debug=True)