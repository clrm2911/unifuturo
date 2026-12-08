CREATE TABLE administrador (
  id_administrador NUMBER PRIMARY KEY,
  nombre VARCHAR2(50) NOT NULL,
  con_a VARCHAR2(100)
);

CREATE TABLE usuario (
  id_usuario NUMBER PRIMARY KEY,
  nombre VARCHAR2(50) NOT NULL,
  con_u VARCHAR2(100),
  tipo VARCHAR2(100),
  name VARCHAR2(100)
);

CREATE TABLE programa (
  id_pro NUMBER PRIMARY KEY,
  nombre VARCHAR2(100),
  descripcion VARCHAR2(100),
  nro_semestres NUMBER,
  costo_ins NUMBER,
  costo_pro NUMBER
);

CREATE TABLE asignatura (
  id_as     NUMBER,
  id_pro    NUMBER,
  semestre  NUMBER,
  nom       VARCHAR2(100),
  descripcion    VARCHAR2(200),
  PRIMARY KEY (id_as, id_pro),
  FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
);

CREATE TABLE configurar (
  id_administrador NUMBER,
  id_pro NUMBER,
  PRIMARY KEY (id_pro, id_administrador),
  FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
  FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
);

CREATE TABLE requisitos (
  id_re NUMBER,
  id_pro NUMBER,
  tipo VARCHAR2(100),
  nom VARCHAR2(100),
  descripcion VARCHAR2(200),
  obligatorio VARCHAR2(100),
  PRIMARY KEY (id_re, id_pro),
  FOREIGN KEY (id_pro) REFERENCES programa(id_pro)
);


CREATE TABLE solicitud (
    id_ins NUMBER PRIMARY KEY,
    id_pro NUMBER,
    id_usuario NUMBER,
    estado VARCHAR2(100),
    FOREIGN KEY (id_pro) REFERENCES programa(id_pro),
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
    CONSTRAINT uq_solicitud UNIQUE (id_usuario, id_pro)
);

CREATE TABLE revisar (
  id_administrador NUMBER,
  id_ins NUMBER,
  PRIMARY KEY (id_administrador, id_ins),
  FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins),
  FOREIGN KEY (id_administrador) REFERENCES administrador(id_administrador)
);

CREATE TABLE pago (
    id_pago NUMBER PRIMARY KEY,
    id_usuario NUMBER,
    id_ins NUMBER,
    monto NUMBER,
    estado_pago VARCHAR2(100),
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
    FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
);

CREATE TABLE contenido (
  id_con NUMBER,
  id_ins NUMBER,
  info VARCHAR2(100),
  nom_con VARCHAR2(100),
  PRIMARY KEY (id_con, id_ins),
  FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
);

CREATE TABLE homologacion (
  id_ho NUMBER,
  id_ins NUMBER,
  justificacion VARCHAR2(100),
  nom_as VARCHAR2(100),
  estado_hom VARCHAR2(100),
  PRIMARY KEY (id_ho, id_ins),
  FOREIGN KEY (id_ins) REFERENCES solicitud(id_ins)
);



CREATE SEQUENCE administrador_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE usuario_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE programa_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE asignatura_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE configurar_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE requisitos_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE solicitud_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE revisar_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE pago_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE contenido_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE homologacion_seq START WITH 1 INCREMENT BY 1;


INSERT INTO administrador (id_administrador, nombre, con_a)
VALUES (administrador_seq.NEXTVAL, 'admin', '1');

INSERT INTO usuario (id_usuario, nombre, con_u, tipo, name)
VALUES (usuario_seq.NEXTVAL, 'Juan', '1', 'Primer ingreso', 'Juan Perez');
INSERT INTO usuario (id_usuario, nombre, con_u, tipo, name)
VALUES (usuario_seq.NEXTVAL, 'Ana', '1', 'Primer ingreso', 'Ana Gomez');
INSERT INTO usuario (id_usuario, nombre, con_u, tipo, name)
VALUES (usuario_seq.NEXTVAL, 'Carlos', '1', 'Transferencia', 'Carlos Lopez');

INSERT INTO programa (id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro)
VALUES (programa_seq.NEXTVAL, 'Ingeniería de Sistemas', 'Programa de Ingeniería de Sistemas', 10, 140800, 120000000);
INSERT INTO programa (id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro)
VALUES (programa_seq.NEXTVAL, 'Ingeniería civil', 'Programa de Ingeniería civil', 10, 140800, 125000000);
INSERT INTO programa (id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro)
VALUES (programa_seq.NEXTVAL, 'Ingeniería industrial', 'Programa de Ingeniería industrial', 10, 140800, 125000000);
INSERT INTO programa (id_pro, nombre, descripcion, nro_semestres, costo_ins, costo_pro)
VALUES (programa_seq.NEXTVAL, 'Negocios internacionales', 'Programa de Negocios internacionales', 8, 140800, 115000000);

INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 1, 1, 'Programación I', 'Introducción a la programación y algoritmos');
INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 1, 5, 'Complejidad', 'Clase de Esmeider');
INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 2, 6, 'Puentes III', 'Puentes y estructuras de concreto');
INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 2, 4, 'Termodinamica', 'Calor intenso');
INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 3, 8, 'Calidad', 'Calidad en procesos industriales');
INSERT INTO asignatura (id_as, id_pro, semestre, nom, descripcion)
VALUES (asignatura_seq.NEXTVAL, 4, 6, 'Estadistica', 'Estadistica aplicada en los negocios');

INSERT INTO configurar (id_administrador, id_pro)
VALUES (1, 1);
INSERT INTO configurar (id_administrador, id_pro)
VALUES (1, 2);
INSERT INTO configurar (id_administrador, id_pro)
VALUES (1, 3);
INSERT INTO configurar (id_administrador, id_pro)
VALUES (1, 4);

INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 1, 'info personal', 'Direccion', 'Direccion residencia', 'Si');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 1, 'info personal', 'Cedula', 'Numero cedula', 'Si');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 2, 'info personal', 'Cedula', 'Numero cedula', 'No');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 2, 'documento', 'Notas Icfes', 'Notas del icfes', 'Si');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 3, 'info personal', 'Direccion', 'Direccion residencia', 'No');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 4, 'documento', 'Carta recomendacion', 'Carta de recomendacion', 'Si');
INSERT INTO requisitos (id_re, id_pro, tipo, nom, descripcion, obligatorio)
VALUES (requisitos_seq.NEXTVAL, 4, 'info personal', 'Direccion', 'Direccion', 'Si');

INSERT INTO solicitud (id_ins, id_pro, id_usuario, estado)
VALUES (solicitud_seq.NEXTVAL, 1, 1, 'Pendiente');
INSERT INTO solicitud (id_ins, id_pro, id_usuario, estado)
VALUES (solicitud_seq.NEXTVAL, 4, 2, 'Pendiente');
INSERT INTO solicitud (id_ins, id_pro, id_usuario, estado)
VALUES (solicitud_seq.NEXTVAL, 3, 3, 'Pendiente');

INSERT INTO revisar (id_administrador, id_ins)
VALUES (1, 1);
INSERT INTO revisar (id_administrador, id_ins)
VALUES (1, 2);
INSERT INTO revisar (id_administrador, id_ins)
VALUES (1, 3);

INSERT INTO pago (id_pago, id_usuario, id_ins, monto, estado_pago)
VALUES (pago_seq.NEXTVAL, 1, 1, 140800, 'Pendiente');
INSERT INTO pago (id_pago, id_usuario, id_ins, monto, estado_pago)
VALUES (pago_seq.NEXTVAL, 2, 2, 140800, 'Pendiente');
INSERT INTO pago (id_pago, id_usuario, id_ins, monto, estado_pago)
VALUES (pago_seq.NEXTVAL, 3, 3, 140800, 'Pagado');

INSERT INTO contenido (id_con, id_ins, info, nom_con)
VALUES (contenido_seq.NEXTVAL, 1, 'Buenavista', 'Direccion');
INSERT INTO contenido (id_con, id_ins, info, nom_con)
VALUES (contenido_seq.NEXTVAL, 1, '3222222222', 'Cedula');
INSERT INTO contenido (id_con, id_ins, info, nom_con)
VALUES (contenido_seq.NEXTVAL, 2, '3123456789', 'Cedula');
INSERT INTO contenido (id_con, id_ins, info, nom_con)
VALUES (contenido_seq.NEXTVAL, 2, 'Notas_icfes.pdf', 'Notas Icfes');
INSERT INTO contenido (id_con, id_ins, info, nom_con)
VALUES (contenido_seq.NEXTVAL, 3, 'Cirvunvalar', 'Direccion');

INSERT INTO homologacion (id_ho, id_ins, justificacion, nom_as, estado_hom)
VALUES (homologacion_seq.NEXTVAL, 1, 'Homologación por estudios previos', 'Programación I','Pendiente');