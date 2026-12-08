
document.addEventListener('DOMContentLoaded', function () {
    const opciones = document.querySelectorAll('.filtro-nacionalidad .opcion');
    const linea = document.querySelector('.linea-indicador');
    const colombia = document.getElementById('colombia');
    const extranjero = document.getElementById('extranjero');

    function moverLineaActiva(opcion) {
        const offsetLeft = opcion.offsetLeft;
        const width = opcion.offsetWidth;
        linea.style.width = width + 'px';
        linea.style.left = offsetLeft + 'px';
    }

    opciones.forEach(opcion => {
        opcion.addEventListener('click', function () {
            opciones.forEach(o => o.classList.remove('activa'));
            this.classList.add('activa');

            if (this.dataset.target === 'colombia') {
                colombia.style.display = 'block';
                extranjero.style.display = 'none';
            } else {
                colombia.style.display = 'none';
                extranjero.style.display = 'block';
            }

            moverLineaActiva(this);
        });
    });

    // Mover la línea al cargarse la página
    moverLineaActiva(document.querySelector('.opcion.activa'));
});

