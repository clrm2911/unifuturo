// La interfaz solo anuncia éxito cuando el servidor lo confirma.
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');
const codigo = fs.readFileSync(__dirname + '/../static/Formulario/form.js', 'utf8');

async function probar(accion, ok) {
  const clics = {};
  const elemento = (id) => ({
    style: {}, value: 'x', classList: { add() {}, remove() {} }, getAttribute: () => '', appendChild() {}, click() {},
    addEventListener: (evento, fn) => { clics[id] = fn; },
  });
  const ctx = vm.createContext({
    console: { log() {}, error() {}, warn() {} },
    document: { getElementById: elemento, querySelector: elemento, querySelectorAll: () => [], addEventListener() {}, createElement: elemento },
    window: { addEventListener() {} }, alert() {},
    fetch: async () => ({ ok, json: async () => (ok ? {} : { error: 'Debe iniciar sesión' }) }),
  });
  vm.runInContext(codigo, ctx);
  const vistos = [];
  ctx.mostrarModalExito = () => vistos.push('exito');
  ctx.mostrarModalError = (m) => vistos.push('error:' + m);
  ctx.renderizarFormularios = ctx.cargarSolicitudes = ctx.cerrarModalHomologacion = () => {};
  if (accion === 'pago') {
    vm.runInContext('formulariosRealizados = [{id: 1}]; formularioSeleccionado = formulariosRealizados[0];', ctx);
    clics['btn-confirmar-pago']();
  } else {
    vm.runInContext("asignaturasGlobal = [{nombre: 'x', id_solicitud: 1}]; confirmarHomologacion('p');", ctx);
  }
  await new Promise((r) => setTimeout(r, 10));
  return { vistos, pagado: vm.runInContext('formulariosRealizados[0] && formulariosRealizados[0].pagado', ctx) };
}

(async () => {
  for (const accion of ['pago', 'homologacion']) {
    assert.deepStrictEqual((await probar(accion, true)).vistos, ['exito'], accion + ' correcto');
    const fallo = await probar(accion, false);
    assert.deepStrictEqual(fallo.vistos, ['error:Debe iniciar sesión'], accion + ' rechazado');
    assert.ok(!fallo.pagado, accion + ' no debe marcarse pagado');
  }
  console.log('OK');
})().catch((e) => { console.error(e.message); process.exit(1); });
