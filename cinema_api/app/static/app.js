"use strict";

const $ = (selector) => document.querySelector(selector);
const state = { token: localStorage.getItem("token"), user: null, screening: null, seat: null, register: false };

// text goes in as text, never as html: movie titles cannot inject scripts
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

const money = (value) => value.toLocaleString("ru-RU") + " сум";
// the api sends cinema time without a timezone, so show it exactly as sent
const dateTime = (value) => new Date(value).toLocaleString("ru-RU",
  { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" });
const seatsWord = (n) => `${n} ${{ one: "место", few: "места" }[new Intl.PluralRules("ru").select(n)] || "мест"}`;

function toast(text) {
  $("#toast").textContent = text;
  $("#toast").classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => $("#toast").classList.remove("show"), 3500);
}

async function api(path, { method = "GET", json, form } = {}) {
  const headers = {};
  if (state.token) headers.Authorization = "Bearer " + state.token;
  let body;
  if (json) { headers["Content-Type"] = "application/json"; body = JSON.stringify(json); }
  if (form) body = new URLSearchParams(form);

  let response;
  try {
    response = await fetch(path, { method, headers, body });
  } catch {
    throw new Error("Нет связи с сервером");
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (response.ok) return data;
  if (response.status === 401 && state.token) {
    setSession(null);
    throw new Error("Сессия закончилась, войдите снова");
  }
  const detail = data?.detail;
  if (Array.isArray(detail)) throw new Error("Проверьте поля: " + detail.map((e) => e.loc.at(-1)).join(", "));
  throw new Error(detail || "Ошибка сервера, попробуйте позже");
}

function setSession(token, user = null) {
  state.token = token;
  state.user = user;
  if (token) localStorage.setItem("token", token);
  else localStorage.removeItem("token");
  const roles = { guest: !user, user: !!user, admin: user?.role === "admin" };
  document.querySelectorAll("[data-show]").forEach((node) => { node.hidden = !roles[node.dataset.show]; });
  $("#user-name").textContent = user?.full_name || "";
}

async function allMovies() {
  const result = [];
  for (;;) {
    const page = await api(`/movies/?skip=${result.length}&limit=100`);
    result.push(...page);
    if (page.length < 100) return result;
  }
}

// ---------- schedule ----------

async function showSchedule() {
  const date = $("#filter-date").value;
  const [movies, screenings] = await Promise.all([
    allMovies(), api("/screenings/" + (date ? "?on_date=" + date : "")),
  ]);
  const upcoming = screenings.filter((s) => new Date(s.start_time) > new Date());
  const shown = date ? movies.filter((m) => upcoming.some((s) => s.movie_id === m.id)) : movies;

  $("#movies").replaceChildren(...shown.map((movie) => {
    const times = upcoming.filter((s) => s.movie_id === movie.id).map((s) => {
      const button = el("button", { className: "time" }, el("b", {}, dateTime(s.start_time)), `${s.hall}, ${money(s.price)}`);
      button.onclick = () => openSeats(s);
      return button;
    });
    return el("article", { className: "movie" },
      el("h2", {}, movie.title, el("span", { className: "age" }, movie.age_rating)),
      el("p", { className: "muted" }, `${movie.duration_minutes} мин. ${movie.description}`),
      times.length ? el("div", { className: "times" }, ...times) : el("span", { className: "muted" }, "Сеансов пока нет"));
  }));
  if (!shown.length) $("#movies").append(el("p", { className: "muted" }, date ? "На эту дату сеансов нет" : "Фильмов пока нет"));
}

// ---------- seats ----------

async function openSeats(screening) {
  try {
    await loadSeats(screening);
    $("#seats-error").textContent = "";
    $("#seats-dialog").showModal();
  } catch (error) { toast(error.message); }
}

async function loadSeats(screening) {
  const info = await api(`/screenings/${screening.id}/seats`);
  const free = new Set(info.free_seats);
  state.screening = screening;
  state.seat = null;
  $("#seats-title").textContent = screening.movie.title;
  $("#seats-info").textContent = `${dateTime(screening.start_time)}, ${screening.hall}. Свободно: ${seatsWord(free.size)}`;
  $("#buy").disabled = true;
  $("#buy").textContent = free.size ? "Выберите место" : "Мест нет";
  $("#seats").replaceChildren(...Array.from({ length: info.total_seats }, (_, i) => {
    const button = el("button", { className: "seat", textContent: i + 1, disabled: !free.has(i + 1) });
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("aria-label", `Место ${i + 1}` + (free.has(i + 1) ? "" : ", занято"));
    button.onclick = () => {
      $("#seats [aria-pressed=true]")?.setAttribute("aria-pressed", "false");
      button.setAttribute("aria-pressed", "true");
      state.seat = i + 1;
      $("#buy").disabled = false;
      $("#buy").textContent = `Купить место ${state.seat} за ${money(screening.price)}`;
    };
    return button;
  }));
}

$("#buy").onclick = async () => {
  if (!state.user) {
    $("#seats-dialog").close();
    openAuth("Войдите, чтобы купить билет");
    return;
  }
  $("#buy").disabled = true;
  try {
    await api("/tickets/", { method: "POST", json: { screening_id: state.screening.id, seat_number: state.seat } });
    $("#seats-dialog").close();
    toast("Билет куплен");
    location.hash = "tickets";
  } catch (error) {
    $("#seats-error").textContent = error.message;
    await loadSeats(state.screening).catch(() => {});
  }
};

// ---------- my tickets ----------

async function showTickets() {
  const tickets = await api("/tickets/me");
  $("#my-tickets").replaceChildren(...tickets.map((ticket) => {
    const row = el("div", { className: "row" }, el("div", {}, el("b", {}, ticket.screening.movie.title),
      el("div", { className: "muted" }, `${dateTime(ticket.screening.start_time)}, ${ticket.screening.hall}, место ${ticket.seat_number}, ${money(ticket.price)}`)));
    if (new Date(ticket.screening.start_time) > new Date()) {
      row.append(removeButton("Вернуть", "Вернуть этот билет?", `/tickets/${ticket.id}`, "Билет возвращён"));
    }
    return row;
  }));
  if (!tickets.length) $("#my-tickets").append(el("p", { className: "muted" }, "Билетов пока нет"));
}

function removeButton(label, question, path, done) {
  const button = el("button", { className: "ghost", textContent: label });
  button.onclick = async () => {
    if (!confirm(question)) return;
    try {
      await api(path, { method: "DELETE" });
      toast(done);
      await render();
    } catch (error) { toast(error.message); }
  };
  return button;
}

// ---------- admin ----------

async function showAdmin() {
  const [movies, screenings] = await Promise.all([allMovies(), api("/screenings/")]);
  $("#screening-form [name=movie_id]").replaceChildren(...movies.map((m) => el("option", { value: m.id }, m.title)));
  $("#admin-movies").replaceChildren(...movies.map((m) => el("div", { className: "row" },
    el("div", {}, `${m.title}, ${m.duration_minutes} мин, ${m.age_rating}`),
    removeButton("Удалить", `Удалить фильм «${m.title}»?`, `/movies/${m.id}`, "Фильм удалён"))));
  $("#admin-screenings").replaceChildren(...screenings.map((s) => el("div", { className: "row" },
    el("div", {}, `${s.movie.title}: ${dateTime(s.start_time)}, ${s.hall}, ${money(s.price)}, ${seatsWord(s.total_seats)}`),
    removeButton("Удалить", "Удалить сеанс? Все проданные на него билеты тоже удалятся.", `/screenings/${s.id}`, "Сеанс удалён"))));
}

function adminForm(selector, path, numbers, done) {
  $(selector).onsubmit = async (event) => {
    event.preventDefault();
    const form = event.target;
    const data = Object.fromEntries(new FormData(form));
    numbers.forEach((name) => { data[name] = Number(data[name]); });
    try {
      await api(path, { method: "POST", json: data });
      form.reset();
      toast(done);
      await render();
    } catch (error) { toast(error.message); }
  };
}
adminForm("#movie-form", "/movies/", ["duration_minutes"], "Фильм добавлен");
adminForm("#screening-form", "/screenings/", ["movie_id", "price", "total_seats"], "Сеанс добавлен");

// ---------- login and registration ----------

function setAuthMode(register) {
  state.register = register;
  $("#auth-title").textContent = register ? "Регистрация" : "Вход";
  $("#auth-submit").textContent = register ? "Зарегистрироваться" : "Войти";
  $("#auth-switch").textContent = register ? "Уже есть аккаунт? Войти" : "Нет аккаунта? Зарегистрироваться";
  $("#name-field").hidden = !register;
  $("#name-field input").disabled = !register;
  $("#auth-form [name=password]").autocomplete = register ? "new-password" : "current-password";
  $("#auth-error").textContent = "";
}

function openAuth(message = "") {
  setAuthMode(false);
  $("#auth-error").textContent = message;
  $("#auth-dialog").showModal();
}

$("#open-login").onclick = () => openAuth();
$("#auth-switch").onclick = () => setAuthMode(!state.register);
$("#logout").onclick = () => { setSession(null); location.hash = "schedule"; render(); };
document.querySelectorAll("[data-close]").forEach((b) => { b.onclick = () => b.closest("dialog").close(); });

$("#auth-form").onsubmit = async (event) => {
  event.preventDefault();
  const { email, password, full_name } = Object.fromEntries(new FormData(event.target));
  $("#auth-submit").disabled = true;
  try {
    if (state.register) await api("/auth/register", { method: "POST", json: { email, password, full_name } });
    const { access_token } = await api("/auth/login", { method: "POST", form: { username: email, password } });
    state.token = access_token;
    setSession(access_token, await api("/auth/me"));
    event.target.reset();
    $("#auth-dialog").close();
    await render();
  } catch (error) {
    $("#auth-error").textContent = error.message;
  } finally {
    $("#auth-submit").disabled = false;
  }
};

// ---------- navigation ----------

const views = { schedule: showSchedule, tickets: showTickets, admin: showAdmin };

async function render() {
  let name = location.hash.slice(1);
  if (!views[name] || (name === "tickets" && !state.user) || (name === "admin" && state.user?.role !== "admin")) name = "schedule";
  Object.keys(views).forEach((key) => { $("#view-" + key).hidden = key !== name; });
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", a.hash === "#" + name));
  try { await views[name](); } catch (error) { toast(error.message); }
}

window.onhashchange = render;
$("#filter-date").onchange = render;

(async () => {
  let user = null;
  if (state.token) user = await api("/auth/me").catch(() => null);
  setSession(user ? state.token : null, user);
  render();
})();
