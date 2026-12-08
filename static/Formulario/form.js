const requisitosCache = {};
let requisitosGlobal = [];
let nombreProgramaGlobal = "";
let formularioGuardado = false; // Indicador si ya se guardó el formulario

function verificarSolicitud(nombrePrograma) {
  fetch(`/verificar_solicitud?programa=${encodeURIComponent(nombrePrograma)}`)
    .then(response => response.json())
    .then(data => {
      if (data.existe) {
        mostrarModalError("Ya tienes una solicitud en curso para este programa.");
      } else {
        mostrarFormulario(nombrePrograma);
      }
    })
    .catch(error => {
      console.error("Error al verificar la solicitud:", error);
      alert("Hubo un problema al verificar la solicitud. Intenta de nuevo.");
    });
}


function mostrarFormulario(nombrePrograma) {
  const contenedorFormulario = document.getElementById("formulario-programa");
  const listaProgramas = document.querySelector(".program-list");

  formularioGuardado = false; // Reiniciar indicador

  document.getElementById("spinner").style.display = "flex";
  listaProgramas.style.display = "none";
  contenedorFormulario.style.display = "block";

  // Ocultar anexos
  document.getElementById("formulario-anexos").style.display = "none";

  if (nombrePrograma === "Programa Simulado") {
    const requisitos = [
      { nombre: "Certificado de notas", obligatorio: true },
      { nombre: "Carta de motivación", obligatorio: false },
      { nombre: "Fotocopia del documento", obligatorio: true },
    ];
    setTimeout(() => {
      construirFormulario(nombrePrograma, requisitos);
    }, 500);
  } else if (requisitosCache[nombrePrograma]) {
    setTimeout(() => {
      construirFormulario(nombrePrograma, requisitosCache[nombrePrograma]);
    }, 300);
  } else {
    fetch(`/requisitos_programa/${encodeURIComponent(nombrePrograma)}`)
      .then((res) => res.json())
      .then((requisitos) => {
        requisitosCache[nombrePrograma] = requisitos;
        construirFormulario(nombrePrograma, requisitos);
      })
      .catch(() => {
        contenedorFormulario.innerHTML =
          "<p>Error al cargar los requisitos. Intenta nuevamente.</p>";
        document.getElementById("spinner").style.display = "none";
      });
  }
}

let datosFormulario = {};  // Aquí se guardará lo que luego enviarás a /guardar_requisitos

function construirFormulario(nombrePrograma, requisitos) {
  const contenedor = document.getElementById("formulario-programa");

  let camposHTML = `
        <div class="program-header">
            <h2>Formulario de Programa: ${nombrePrograma}</h2>
            <form id="formulario-aplicacion">
                <div class="form-group">
                    <label>Nombre <span style="color:red">*</span></label>
                    <input type="text" name="name" required>
                </div>
                <div class="requisitos-box">
    `;

requisitos.forEach((req, i) => {
  if (req.tipo === "info personal") {
    const esObligatorio = req.obligatorio.toLowerCase() === "si";
    camposHTML += `
      <div class="form-group">
        <label>${req.nombre} ${esObligatorio ? '<span style="color:red">*</span>' : ""}</label>
        <input type="text" name="requisito_${req.id_re}" ${esObligatorio ? "required" : ""}>
      </div>
    `;
  }
});

  camposHTML += `
                </div>
                <div style="display: flex; gap: 10px; margin-top: 20px;">
                    <button type="submit" class="btn btn-primary">Guardar</button>
                    <button type="button" id="btn-volver" class="btn btn-primary">Volver a programas</button>
                    <button type="button" id="btn-anexar" class="btn btn-secondary" disabled>Anexar Documentos</button>
                </div>
            </form>
        </div>
    `;

  contenedor.innerHTML = camposHTML;
  contenedor.scrollIntoView({ behavior: "smooth" });

  document.getElementById("spinner").style.display = "none";

  formularioGuardado = false;

  const formulario = document.getElementById("formulario-aplicacion");
  const botonAnexar = document.getElementById("btn-anexar");

  //Aqui se manda la solicitud al backend
  formulario.addEventListener("submit", function (e) {
    e.preventDefault();
    const formData = new FormData(this);
    formData.append("programa_id", obtenerProgramaId(nombrePrograma));
    const cantReqInf = requisitos.filter(req => req.tipo === "info personal").length;
    formData.append("cant_req_inf", cantReqInf);
    

    fetch("/formulario", {
      method: "POST",
      body: formData,
    })
      .then((response) => {
        if (!response.ok) throw new Error("Error al guardar");
        return response.json();
      })
      .then((data) => {
        formularioGuardado = true;
        botonAnexar.disabled = false;
        botonAnexar.classList.remove("btn-secondary");
        botonAnexar.classList.add("btn-primary");
        mostrarModalExito("¡Datos guardados exitosamente!");
        // Guarda los datos del formulario para usarlos más tarde
        datosFormulario = formDataToObject(formData);
      })
      .catch((error) => {
        console.error("Error al enviar el formulario:", error);
        alert("Hubo un error al guardar. Inténtalo de nuevo.");
      });
  });

  botonAnexar.addEventListener("click", () => {
    if (!formularioGuardado) {
      alert("Primero guarda el formulario.");
      return;
    }

    document.getElementById("formulario-programa").style.display = "none";
    document.getElementById("formulario-anexos").style.display = "block";

    // 🔽 Mostrar título dinámico en la sección de anexos
    document.getElementById(
      "titulo-anexos"
    ).textContent = `Documentos para: ${nombrePrograma}`;

    // Llenar los documentos
    llenarDocumentosFaltantes(nombrePrograma, requisitos);
    document
      .getElementById("formulario-anexos")
      .scrollIntoView({ behavior: "smooth" });
  });

  document.getElementById("btn-volver").addEventListener("click", () => {
    contenedor.innerHTML = "";
    document.getElementById("formulario-programa").style.display = "none";
    document.getElementById("formulario-anexos").style.display = "none";
    document.querySelector(".program-list").style.display = "flex";
    document
      .querySelector(".program-list")
      .scrollIntoView({ behavior: "smooth" });
  });
}

function obtenerProgramaId(nombrePrograma) {
  const programas =
    JSON.parse(localStorage.getItem("programas_disponibles")) || [];
  const programa = programas.find((p) => p.nombre === nombrePrograma);
  return programa ? programa.id_pro : 999;
}

function formDataToObject(formData) {
  const obj = {};
  for (let [key, value] of formData.entries()) {
    obj[key] = value;
  }
  return obj;
}

function llenarDocumentosFaltantes(nombrePrograma, requisitos) {
  requisitosGlobal = requisitos;
  nombreProgramaGlobal = nombrePrograma;
  const tbody = document.querySelector("#tabla-documentos tbody");
  tbody.innerHTML = "";

  requisitos.forEach((doc, i) => {
    if (doc.tipo === "documento") {
      const row = document.createElement("tr");
      row.innerHTML = `
              <td>${doc.nombre}</td>
              <td>
                  <button class="btn btn-primary btn-sm" onclick="abrirVentanaAdjunto(${i})">
                      <ion-icon name="cloud-upload-outline"></ion-icon> Subir
                  </button>
              </td>
              <td style="text-align:center;"><input type="checkbox" id="check_${i}"></td>
          `;
      tbody.appendChild(row); 
    }
  });
  
}

let indexActual = null;

function abrirVentanaAdjunto(index) {
  indexActual = index;
  document.getElementById("nombre-doc").value = "";
  document.getElementById("modal-overlay").style.display = "flex";
}

function cerrarVentanaAdjunto() {
  document.getElementById("modal-overlay").style.display = "none";
}

let archivosAdjuntos = {}; // clave: índice, valor: nombre del archivo ingresado

function adjuntarDocumento() {
  const nombre = document.getElementById("nombre-doc").value.trim();
  if (!nombre) {
    mostrarModalAdvertencia("Debe ingresar un nombre de documento válido.");
    return;
  }

  archivosAdjuntos[indexActual] = nombre;

  document.getElementById(`check_${indexActual}`).checked = true;
  cerrarVentanaAdjunto();
}

// ENVIAR SOLICITUD Y CAMBIAR A "PAGOS"

document.addEventListener("DOMContentLoaded", () => {
  const botonEnviar = document.getElementById("btn-enviar-solicitud");

  botonEnviar.addEventListener("click", () => {
    const checkboxes = document.querySelectorAll(
      '#tabla-documentos input[type="checkbox"]'
    );
    const todosMarcados = Array.from(checkboxes).every((cb) => cb.checked);

    if (!todosMarcados) {
      mostrarModalAdvertencia("Debe adjuntar todos los documentos antes de enviar la solicitud.");
      return;
    }

    const inputs = document.querySelectorAll('[name^="requisito_"]');
    const datosFormulario = {};

    inputs.forEach(input => {
      datosFormulario[input.name] = input.value;
    });

    const requisitosParaEnviar = requisitosGlobal.map((req, i) => {
    const base = {
      nom_con: req.nombre,
      info: req.descripcion || "Sin descripción",
      tipo: req.tipo,
      obligatorio: req.obligatorio,
      id_pro: req.id_pro,
      id_re: req.id_re
    };

    if (req.tipo === "documento") {
      return {
        ...base,
        archivo_usuario: archivosAdjuntos[i] || null  // solo si es tipo documento
      };
    }

    return base; // para tipo "info personal"
    });

    fetch("/guardar_requisitos", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        requisitos: requisitosParaEnviar,
        nombrePrograma: nombreProgramaGlobal,  // Usa variable global o pasa como parámetro
        datosFormulario: datosFormulario,
      }),
    })
    .then((response) => response.json())
    .then((data) => {
      console.log("Respuesta del servidor:", data);
      if (data.error) {
        mostrarModalAdvertencia(data.error);
        return;
      }
      mostrarModalAdvertencia("Solicitud enviada, Recarga la pagina");
    })
    .catch((error) => {
      console.error("Error al enviar los datos:", error);
    });
    // Ir a la sección de pagos
    const itemPagos = document.querySelector(
      '.menu-item[data-section="pagos"]'
    );
    if (itemPagos) itemPagos.click();

    // Resetear vista de programas
    document.getElementById("formulario-anexos").style.display = "none";
    document.getElementById("formulario-programa").innerHTML = "";
    document.querySelector(".program-list").style.display = "flex";
  });
});

function mostrarModalExito(mensaje) {
  document.getElementById("mensaje-exito").textContent = mensaje;
  document.getElementById("modal-exito").style.display = "flex";
}

function cerrarModalExito() {
  document.getElementById("modal-exito").style.display = "none";
}

function abrirModalInfo(button) {
  const nombre = button.getAttribute("data-nombre");
  const descripcion = button.getAttribute("data-descripcion");
  const costoPrograma = parseFloat(button.getAttribute("data-programa")) || 0;

  document.getElementById("modal-nombre-programa").textContent = nombre;
  document.getElementById("modal-descripcion").textContent = descripcion;
  document.getElementById("modal-programa").textContent =
    costoPrograma.toLocaleString();

  document.getElementById("modal-info").style.display = "flex";
}

function cerrarModalInfo() {
  document.getElementById("modal-info").style.display = "none";
}

// Estado global para almacenar formularios
let formulariosRealizados = [];

// Función para cargar formularios desde backend (Flask)
// Simulamos fetch aquí; luego modificar para fetch real

//function cargarFormularios() {
  // Simulación: siempre inicia sin pagar
//  formulariosRealizados = [
//    {
//      id: 1234,
//      nombrePrograma: "Programa Simulado",
//      fecha: new Date().toISOString(),
//      pagado: false, // 👈 Siempre comienza como no pagado
//      estado: "Pendiente de pago",
//    },
//  ];
//  renderizarFormularios();
//}

function cargarFormularios() {
  fetch('/obtener_pagos')
    .then(response => {
      if (!response.ok) throw new Error("Error al obtener pagos");
      return response.json();
    })
    .then(data => {
      formulariosRealizados = data; //aqui viene la lista de pagos
      renderizarFormularios();
    })
    .catch(error => {
      console.error("Error cargando formularios:", error);
    });
}

function renderizarFormularios() {
  const contenedor = document.getElementById("lista-formularios");
  const mensajeNoForm = document.getElementById("mensaje-no-formularios");
  const formularioPago = document.getElementById("formulario-pago");

  formularioPago.style.display = "none";

  if (!formulariosRealizados.length) {
    mensajeNoForm.style.display = "block";
    contenedor.innerHTML = "";
    return;
  }

  mensajeNoForm.style.display = "none";

  let html = "";
  formulariosRealizados.forEach((form) => {
    const estado = form.pagado ? "En revisión" : "Pendiente de pago";
    const estadoColor = form.pagado ? "green" : "orange";

    html += `
      <div class="formulario-item" style="background: #f9f9f9; padding: 15px 20px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 6px rgba(0,0,0,0.1);">
        <div style="display: flex; align-items: center; gap: 10px; font-weight: 600; color: #162938;">
          <ion-icon name="document-text-outline" style="font-size: 24px;"></ion-icon>
          <div>
            <div>${form.nombrePrograma}</div>
            <div style="font-size: 0.9rem; color: ${estadoColor}; font-weight: bold;">${estado}</div>
          </div>
        </div>
        ${
          !form.pagado
            ? `
          <button class="btn btn-primary btn-pagar" data-id="${form.id}">
            <ion-icon name="card-outline"></ion-icon> Pagar
          </button>
        `
            : ""
        }
      </div>
    `;
  });

  contenedor.innerHTML = html;

  document.querySelectorAll(".btn-pagar").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      const idFormulario = e.currentTarget.getAttribute("data-id");
      abrirPago(idFormulario);
    });
  });
}

let formularioSeleccionado = null;

function abrirPago(idFormulario) {
  formularioSeleccionado = formulariosRealizados.find(
    (f) => f.id == idFormulario
  );
  if (!formularioSeleccionado) return;

  // Mostrar formulario pago
  document.getElementById("formulario-pago").style.display = "flex";

  // Limpiar inputs pago y deshabilitar botón
  document.getElementById("num-tarjeta").value = "";
  document.getElementById("fecha-exp").value = "";
  document.getElementById("cvv").value = "";
  document.getElementById("btn-confirmar-pago").disabled = true;
}

// Validar inputs para habilitar botón confirmar pago
const inputsPago = [
  document.getElementById("num-tarjeta"),
  document.getElementById("fecha-exp"),
  document.getElementById("cvv"),
];
inputsPago.forEach((input) =>
  input.addEventListener("input", validarCamposPago)
);

function validarCamposPago() {
  const numTarjeta = document.getElementById("num-tarjeta").value.trim();
  const fechaExp = document.getElementById("fecha-exp").value.trim();
  const cvv = document.getElementById("cvv").value.trim();

  // Validaciones simples: no vacíos, tarjeta solo números y espacios, cvv numérico 3-4 dígitos
  const tarjetaValida = /^[0-9\s]{13,19}$/.test(numTarjeta.replace(/ /g, ""));
  const cvvValido = /^[0-9]{3,4}$/.test(cvv);

  const habilitar =
    numTarjeta !== "" &&
    fechaExp !== "" &&
    cvv !== "" &&
    tarjetaValida &&
    cvvValido;

  document.getElementById("btn-confirmar-pago").disabled = !habilitar;
}

// Confirmar pago simulado
document.getElementById("btn-confirmar-pago").addEventListener("click", () => {
  const id = formularioSeleccionado.id;

  fetch('/confirmar_pago', {
    method: 'POST',
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ id })
  })
  .then(async response => {
    const data = await response.json();
    // Solo se marca como pagado si el servidor lo confirma
    if (!response.ok) return mostrarModalError(data.error);

    mostrarModalExito("Pago procesado exitosamente.");

    // Cambiar estado del formulario a pagado
    const index = formulariosRealizados.findIndex((f) => f.id === id);
    if (index !== -1) {
      formulariosRealizados[index].pagado = true;
      formulariosRealizados[index].estado = "Pago Aceptado";
    }

    // Ocultar formulario de pago
    document.getElementById("formulario-pago").style.display = "none";

    // Recargar lista de formularios y solicitudes
    renderizarFormularios();
    cargarSolicitudes();
  })
  .catch(error => {
    console.error("Error al enviar confirmación de pago:", error);
    mostrarModalError("No se pudo confirmar el pago.");
  });
});

// Al cargar la pestaña pagos (cuando se hace click en menú)
document
  .querySelector('.menu-item[data-section="pagos"]')
  .addEventListener("click", () => {
    cargarFormularios();
  });

document.addEventListener("DOMContentLoaded", () => {
  const menuItems = document.querySelectorAll(".menu-item");
  const sections = document.querySelectorAll(".content-section");

  menuItems.forEach((item) => {
    item.addEventListener("click", () => {
      menuItems.forEach((i) => i.classList.remove("active"));
      sections.forEach((sec) => sec.classList.remove("active"));

      item.classList.add("active");
      const sectionId = item.getAttribute("data-section");
      document.getElementById(sectionId).classList.add("active");
    });
  });
});
document
  .getElementById("link-programas")
  ?.addEventListener("click", function (e) {
    e.preventDefault();
    // Simular click en el menú 'Programas Disponibles'
    const programasItem = document.querySelector(
      '.menu-item[data-section="programas"]'
    );
    if (programasItem) programasItem.click();
  });


function cargarSolicitudes() {
  fetch('/obtener_solicitudes')
    .then(response => {
      if (!response.ok) throw new Error("Error al obtener solicitudes");
      return response.json();
    })
    .then(data => {
      solicitudesRealizados = data; //aqui viene la lista de solicitudes
      mostrarEnSolicitudes(solicitudesRealizados);
    })
    .catch(error => {
      console.error("Error cargando solicitudes:", error);
    });
}


function mostrarEnSolicitudes(solicitudesRealizados) {
  const contenedor = document.getElementById("contenedor-solicitudes");
  contenedor.innerHTML = "";
  
  //const solicitudes = formulariosRealizados.filter((f) => f.pagado);

  const solicitudes = solicitudesRealizados;

  // ✅ Si no hay solicitudes
  if (!solicitudes.length) {
    contenedor.innerHTML = `
      <div class="solicitudes-box">
        <h2>Estado de Solicitud</h2>
        <p style="text-align:center; color: #888;">No hay solicitudes registradas.</p>
      </div>
    `;
    return;
  }

  // ✅ Si hay solicitudes, mostrar la tabla estilizada
  let tablaHTML = `
    <h2>Estado de Solicitud</h2>
    <div class="solicitudes-box">
      <table>
        <thead>
          <tr>
            <th>Nombre del Programa</th>
            <th>Estado</th>
          </tr>
        </thead>
        <tbody>
  `;

  solicitudes.forEach((form, index) => {
    const estadoClase =
      form.estado_pago === "Aceptado"
        ? "aceptado"
        : form.estado_pago === "Rechazado"
        ? "rechazado"
        : "en-revision";

    tablaHTML += `
      <tr>
        <td>${form.nombrePrograma}</td>
        <td class="estado ${estadoClase}">${form.estado}</td>
      </tr>
    `;
  });

  tablaHTML += `
        </tbody>
      </table>
    </div>
  `;

  contenedor.innerHTML = tablaHTML;
}

//quitar esto despues que se conecte
//function actualizarEstadoSolicitud(index, nuevoEstado) {
//  if (!["Aceptado", "Rechazado"].includes(nuevoEstado)) return;
//  formulariosRealizados[index].estado = nuevoEstado;
//  mostrarEnSolicitudes();
//}

document
  .querySelector('.menu-item[data-section="solicitudes"]')
  .addEventListener("click", () => {
    cargarSolicitudes()
    //mostrarEnSolicitudes();
  });

const menuItems = document.querySelectorAll(".menu-item");
const sections = document.querySelectorAll(".content-section");

menuItems.forEach((item) => {
  item.addEventListener("click", () => {
    menuItems.forEach((i) => i.classList.remove("active"));
    sections.forEach((sec) => sec.classList.remove("active"));

    item.classList.add("active");
    const sectionId = item.getAttribute("data-section");
    document.getElementById(sectionId).classList.add("active");

    // Mostrar datos dinámicos si es sección de homologación
    if (sectionId === "homologacion") {
      mostrarHomologacion("Programa Simulado");
    }
  });
});
// DATOS SIMULADOS
const materiasSimuladas = [
  { id: 1, nombre: "Matemáticas I" },
  { id: 2, nombre: "Física General" },
  { id: 3, nombre: "Programación Básica" },
  { id: 4, nombre: "Química Orgánica" },
];

let solicitudesHomologacionSimuladas = [
  {
    id: 102,
    programa: "Programa Simulado",
    materia: "Física General",
    textoSolicitud: "Homologación solicitada para Física General.",
    estado: "Aceptado",
  },
  {
    id: 101,
    programa: "Programa Simulado 2",
    materia: "Cocina",
    textoSolicitud: "Homologación solicitada para Cocina.",
    estado: "Aceptado",
  },
];

let asignaturasGlobal = {};
let materiasGlobal = {};

// FUNCIONES PRINCIPALES
function mostrarHomologacion(nombrePrograma) {
  const contenedor = document.getElementById("contenido-homologacion");
  contenedor.innerHTML = `
    <div>
      <h2>Homologaciones</h2>
      <p><strong>Programa aprobado:</strong> ${nombrePrograma}</p>
      <button class="btn btn-primary" id="btn-abrir-homologar">Homologar</button>
      <button class="btn btn-primary" onclick="abrirModalVerHomologaciones()">Ver Historial</button>
    </div>
  `;



  document.getElementById("btn-abrir-homologar").onclick = () => {

    fetch('/obtener_materias')
    .then(response => {
      if (!response.ok) throw new Error("Error al obtener pagos");
      return response.json();
    })
    .then(data => {
      asignaturasHomologacion = data; //aqui viene la lista de materias
      if (!asignaturasHomologacion || asignaturasHomologacion.length === 0) {
      mostrarModalError("Solo puedes homologar si ya tienes una solicitud aceptada.");
      return;
    }
    asignaturasGlobal = asignaturasHomologacion;
    abrirModalHomologacion(asignaturasHomologacion);
    })
    .catch(error => {
      console.error("Error cargando formularios:", error);
    });
  };

  // Asegurar handlers en cada carga
  document.getElementById("btn-cancelar-homologacion").onclick = cerrarModalHomologacion;
  document.getElementById("btn-confirmar-homologacion").onclick = () => confirmarHomologacion(nombrePrograma);
  document.getElementById("buscador-materias").addEventListener("input", filtrarMaterias);

  llenarSelectMaterias(asignaturasHomologacion);
  cargarHomologaciones(nombrePrograma);
}

function abrirModalHomologacion(asignaturasHomologacion) {
  document.getElementById("modal-homologar").style.display = "block";
  document.getElementById("buscador-materias").value = "";
  document.getElementById("texto-homologacion").value = "";
  llenarSelectMaterias(asignaturasHomologacion);
}

function cerrarModalHomologacion() {
  document.getElementById("modal-homologar").style.display = "none";
}

function llenarSelectMaterias(materias) {
  const select = document.getElementById("select-materias");
  select.innerHTML = "";
  materias.forEach((m) => {
    const option = document.createElement("option");
    //option.value = m.id;
    option.textContent = m.nombre;
    select.appendChild(option);
  });
}

function filtrarMaterias() {
  const filtro = document.getElementById("buscador-materias").value.toLowerCase();
  const filtradas = asignaturasGlobal.filter((m) =>
    m.nombre.toLowerCase().includes(filtro)
  );
  llenarSelectMaterias(filtradas);
}

function confirmarHomologacion(nombrePrograma) {
  const select = document.getElementById("select-materias");
  const texto = document.getElementById("texto-homologacion").value.trim();

  if (!select.value) return mostrarModalAdvertencia("Selecciona una materia.");
  if (!texto) return mostrarModalAdvertencia("Debes escribir una justificación.");

  const materia = asignaturasGlobal.find((m) => m.nombre == select.value);
  if (!materia) return mostrarModalAdvertencia("Materia inválida.");

  //solicitudesHomologacionSimuladas.push({
  //  id: Date.now(),
  //  programa: nombrePrograma,
  //  materia: materia.nombre,
  //  textoSolicitud: texto,
  //  estado: "En revisión",
  //});

  fetch("/guardar_homologaciones", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    homologaciones: [
      {
        id_solicitud: materia.id_solicitud,
        nombre: materia.nombre
      }
    ],
    texto
  }),
})
  .then(async (response) => {
    const data = await response.json();
    if (!response.ok) return mostrarModalError(data.error);
    mostrarModalExito("Homologacion enviada.");
    cerrarModalHomologacion();
  })
  .catch((error) => {
    console.error("Error al enviar la homologación:", error);
    mostrarModalError("No se pudo enviar la homologación.");
  });
}

function abrirModalVerHomologaciones() {
  document.getElementById("modal-ver-homologaciones").style.display = "block";
  cargarHomologaciones("Programa Simulado");
}

function cargarHomologaciones(nombrePrograma) {
  const tbody = document.getElementById("tabla-homologaciones-body");
  tbody.innerHTML = "";

  fetch('/obtener_homologaciones')
    .then(response => {
      if (!response.ok) throw new Error("Error al obtener homologaciones");
      return response.json();
    })
    .then(data => {
      const materiasHomologacion = data;

      if (!materiasHomologacion || materiasHomologacion.length === 0) {
        alert("No ha realizado ninguna homologación aún.");
        return;
      }

      materiasGlobal = materiasHomologacion;

      materiasGlobal.forEach((s) => {
        const tr = document.createElement("tr");
        const estadoClase =
          s.estado_hom === "Aceptado" ? "estado aceptado" :
          s.estado_hom === "Rechazado" ? "estado rechazado" :
          "estado en-revision";

        tr.innerHTML = `
          <td>${s.nom_as}</td>
          <td class="${estadoClase}">${s.estado_hom}</td>
        `;
        tbody.appendChild(tr);
      });
    })
    .catch(error => {
      console.error("Error cargando homologaciones:", error);
    });
}


// FUNCIONALIDAD DE CAMBIO DE PESTAÑAS
function mostrarTab(tabId) {
  const secciones = document.querySelectorAll('.tab');
  secciones.forEach(seccion => seccion.style.display = 'none');

  const seccionActiva = document.getElementById(tabId);
  if (seccionActiva) {
    seccionActiva.style.display = 'block';
  }

  // Si usas botones de pestañas con clase, puedes opcionalmente activar estilos:
  const botones = document.querySelectorAll('.tabs button');
  botones.forEach(btn => btn.classList.remove('active'));

  const btnActivo = Array.from(botones).find(btn =>
    btn.getAttribute('onclick')?.includes('${tabId}')
  );
  if (btnActivo) {
    btnActivo.classList.add('active');
  }
}

function mostrarModalError(mensaje) {
  document.getElementById("mensaje-error").textContent = mensaje;
  document.getElementById("modal-error").style.display = "flex";
}

function cerrarModalError() {
  document.getElementById("modal-error").style.display = "none";
}
//AGREGAMEEEEEEE
function mostrarModalAdvertencia(mensaje) {
  document.getElementById("mensaje-advertencia").textContent = mensaje;
  document.getElementById("modal-advertencia").style.display = "flex";
}

function cerrarModalAdvertencia() {
  document.getElementById("modal-advertencia").style.display = "none";
}