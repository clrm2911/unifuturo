from flask import Flask, render_template, jsonify, request
import os
import oracledb

app = Flask(__name__)

# Configuración de la conexión
# Credenciales por variables de entorno (ver .env.example)
usuario = os.environ.get("ORACLE_USER", "admin")
password = os.environ.get("ORACLE_PASSWORD", "")
dsn = oracledb.makedsn(
    os.environ.get("ORACLE_HOST", "localhost"),
    int(os.environ.get("ORACLE_PORT", "1521")),
    service_name=os.environ.get("ORACLE_SERVICE", "XEPDB1"),  # XE si aplica
)

# Función de conexión
def obtener_conexion():
    try:
        return oracledb.connect(user=usuario, password=password, dsn=dsn)
    except Exception as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

# Página principal (renderiza index.html desde templates/)
@app.route("/")
def home():
    return render_template("index.html")

# Endpoint para crear tablas
@app.route("/crear_tablas", methods=["POST"])
def crear_tablas():
    conexion = obtener_conexion()
    if not conexion:
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500

    sentencias = [
    """
    CREATE TABLE administrador (
      id_administrador NUMBER PRIMARY KEY,
      con_a VARCHAR2(100)
    )
    """,
    """
    CREATE TABLE usuario (
      id_usuario NUMBER PRIMARY KEY,
      con_u VARCHAR2(100),
      tipo VARCHAR2(100)
    )
    """,
    """
    CREATE TABLE programa (
      id_pro NUMBER PRIMARY KEY,
      estado VARCHAR2(100),
      nombre VARCHAR2(100),
      descripcion VARCHAR2(100),
      nro_semestres NUMBER,
      costo_ins NUMBER,
      costo_pro NUMBER
    )
    """,
    """
    CREATE TABLE asignatura (
      id_as NUMBER,
      id_pro NUMBER,
      semestre NUMBER,
      nom VARCHAR2(100),
      descripcion VARCHAR2(200),
      PRIMARY KEY (id_as, id_pro),
      FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
    )
    """,
    """
    CREATE TABLE configurar (
      id_administrador NUMBER,
      id_pro NUMBER,
      PRIMARY KEY (id_pro, id_administrador),
      FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
      FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
    )
    """,
    """
    CREATE TABLE requisitos (
      id_re NUMBER,
      id_pro NUMBER,
      tipo NUMBER,
      nom VARCHAR2(100),
      descripcion VARCHAR2(200),
      obligatorio VARCHAR2(100),
      PRIMARY KEY (id_re, id_pro),
      FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
    )
    """,
    """
    CREATE TABLE pago (
      id_pago NUMBER,
      id_usuario NUMBER,
      monto NUMBER,
      estado_pago VARCHAR2(100),
      PRIMARY KEY (id_pago, id_usuario),
      FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
    )
    """,
    """
    CREATE TABLE solicitud (
        id_ins NUMBER PRIMARY KEY,
        id_pro NUMBER,
        id_usuario NUMBER,
        id_pago NUMBER,
        estado VARCHAR2(100),
        FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
        FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
        FOREIGN KEY (id_pago, id_usuario) REFERENCES pago(id_pago, id_usuario)
    )
    """,
    """
    CREATE TABLE revisar (
      id_administrador NUMBER,
      id_ins NUMBER,
      PRIMARY KEY (id_administrador, id_ins),
      FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins),
      FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
    )
    """,
    """
    CREATE TABLE contenido (
      id_ho NUMBER,
      id_ins NUMBER,
      info VARCHAR2(100),
      nom_con VARCHAR2(100),
      PRIMARY KEY (id_ho, id_ins),
      FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
    )
    """,
    """
    CREATE TABLE homologacion (
      id_ho NUMBER,
      id_ins NUMBER,
      justificacion VARCHAR2(100),
      nom_as VARCHAR2(100),
      estado_hom VARCHAR2(100),
      PRIMARY KEY (id_ho, id_ins),
      FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
    )
    """
  ]

    errores = []
    cursor = conexion.cursor()
    for sentencia in sentencias:
        try:
            cursor.execute(sentencia)
        except oracledb.DatabaseError as e:
            error, = e.args
            errores.append(error.message)
    cursor.close()
    conexion.close()

    if errores:
        return jsonify({"errores": errores}), 400
    return jsonify({"mensaje": "Tablas creadas con éxito"})

# Endpoint para eliminar tablas
@app.route("/eliminar_tablas", methods=["DELETE"])
def eliminar_tablas():
    conexion = obtener_conexion()
    if not conexion:
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500

    tablas = [
        "homologacion", "contenido", "revisar", "solicitud", "pago",
        "requisitos", "configurar", "asignatura", "programa", "usuario", "administrador"
    ]
    errores = []
    cursor = conexion.cursor()
    for tabla in tablas:
        try:
            cursor.execute(f"DROP TABLE {tabla} CASCADE CONSTRAINTS")
        except oracledb.DatabaseError as e:
            error, = e.args
            errores.append(f"{tabla}: {error.message}")
    cursor.close()
    conexion.close()

    if errores:
        return jsonify({"errores": errores}), 400
    return jsonify({"mensaje": "Tablas eliminadas con éxito"})

if __name__ == "__main__":
    app.run(debug=True)
