/* Handles login/register/logout and reflects auth state in the header. */

const AuthModule = (() => {
  function saveSession(token, user) {
    localStorage.setItem("airport_token", token);
    localStorage.setItem("airport_user", JSON.stringify(user));
  }

  function clearSession() {
    localStorage.removeItem("airport_token");
    localStorage.removeItem("airport_user");
  }

  function getUser() {
    try {
      return JSON.parse(localStorage.getItem("airport_user"));
    } catch (e) {
      return null;
    }
  }

  async function login(email, password) {
    const res = await ApiModule.post("/auth/login", { email, password });
    saveSession(res.token, res.user);
    return res.user;
  }

  async function register(name, email, password) {
    const res = await ApiModule.post("/auth/register", { name, email, password });
    saveSession(res.token, res.user);
    return res.user;
  }

  function logout() {
    clearSession();
    window.location.href = "/";
  }

  function renderAuthUI() {
    const badge = document.getElementById("userBadge");
    const authLink = document.getElementById("authLink");
    const user = getUser();

    if (user && badge) {
      badge.textContent = `Hi, ${user.name.split(" ")[0]}`;
    }
    if (user && authLink) {
      authLink.textContent = "Log out";
      authLink.href = "#";
      authLink.addEventListener("click", (e) => {
        e.preventDefault();
        logout();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", renderAuthUI);

  return { login, register, logout, getUser };
})();
