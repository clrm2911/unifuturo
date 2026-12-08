const wrass = document.querySelector('.wrass');
const loginLink = document.querySelector('.login-link');
const registerLink = document.querySelector('.register-link');
const iconClose = document.querySelector('.icon-close');

registerLink.addEventListener('click', () => {
    wrass.classList.add('active');
    clearClientToast();
});

loginLink.addEventListener('click', () => {
    wrass.classList.remove('active');
    clearClientToast();
});

iconClose.addEventListener('click', () => {
    window.location.href = '/bachillerato';
});

function clearClientToast() {
    const clientToast = document.querySelector('.toast.client-toast');
    if(clientToast) clientToast.remove();
}

// Validación registro con toast personalizado
document.querySelector('.register form').addEventListener('submit', function(e) {
    const password = this.querySelector('input[name="contrasena1"]').value;
    const confirmPassword = this.querySelector('input[name="contrasena2"]').value;

    clearClientToast(); // Borra toasts anteriores

    if (password !== confirmPassword) {
        e.preventDefault();

        // Crear toast
        const toast = document.createElement('div');
        toast.className = 'toast client-toast';  // Usa las clases del toast del backend
        toast.textContent = 'Las contraseñas no coinciden';

        // Insertar justo después del h2 o del mensaje de error backend
        const mensajeErrorBackend = this.parentElement.querySelector('.input-error');
        if (mensajeErrorBackend) {
            mensajeErrorBackend.insertAdjacentElement('afterend', toast);
        } else {
            const titulo = this.parentElement.querySelector('h2');
            if (titulo) {
                titulo.insertAdjacentElement('afterend', toast);
            } else {
                this.prepend(toast);
            }
        }

        // Quitar toast después de 4 segundos
        setTimeout(() => {
            toast.remove();
        }, 4000);
    }
});

window.addEventListener('DOMContentLoaded', () => {
    const activeForm = document.body.dataset.activeForm;

    if (activeForm === 'register') {
        wrass.classList.add('active');  // Mostrar formulario registro
    } else {
        wrass.classList.remove('active');  // Mostrar formulario login (inscripción)
    }

    // Desaparecer mensajes toast backend después de 3 seg
    const toastBackend = document.querySelector('.toast:not(.client-toast)');
    if (toastBackend) {
        setTimeout(() => {
            toastBackend.classList.add('hide');
        }, 3000);
    }
});
