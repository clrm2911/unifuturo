let menuAbierto = false;

function showLoginRoles() {
  const container = document.getElementById('login-options');
  container.innerHTML = `
    <button class="role-button" onclick="window.location.href='/bachillerato'">Bachillerato</button>
    <button class="role-button" onclick="window.location.href='/administrador/login'">Administrador</button>
  `;
  menuAbierto = true;
  setTimeout(() => {
    document.addEventListener('click', clickOutsideHandler);
  }, 0); // Espera a que termine el evento actual
}

function clickOutsideHandler(e) {
  const loginBox = document.querySelector('.login-box');
  if (!loginBox.contains(e.target)) {
    const container = document.getElementById('login-options');
    container.innerHTML = `
      <button class="login-button" onclick="showLoginRoles()">Portales</button>
    `;
    document.removeEventListener('click', clickOutsideHandler);
    menuAbierto = false;
  }
}
