const passwordInput = document.getElementById("password");
const passwordHelp = document.getElementById("passwordHelp");
const btnRegistro = document.getElementById("btnRegistro");

passwordInput.addEventListener("input", () => {
  const password = passwordInput.value;

  // Validaciones
  const minLength = /.{8,}/.test(password);
  const upper = /[A-Z]/.test(password);
  const lower = /[a-z]/.test(password);
  const number = /[0-9]/.test(password);
  const special = /[!@#$%^&*(),.?":{}|<>]/.test(password);

  if (minLength && upper && lower && number && special) {
    passwordHelp.classList.remove("invalid");
    passwordHelp.classList.add("valid");
    btnRegistro.disabled = false; // Habilitar botón
  } else {
    passwordHelp.classList.remove("valid");
    passwordHelp.classList.add("invalid");
    btnRegistro.disabled = true; // Deshabilitar botón
  }
});
