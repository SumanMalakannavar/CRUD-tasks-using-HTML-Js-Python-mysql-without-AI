const form = document.querySelector("#user-form");
const notice = document.querySelector("#notice");
const userList = document.querySelector("#user-list");
const userCount = document.querySelector("#user-count");
const formTitle = document.querySelector("#form-title");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const passwordInput = form.elements.password;

let editingUserId = null;
let users = [];

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.detail || "The request could not be completed.");
  }
  return result;
}

function showNotice(message, isError = false) {
  notice.textContent = message;
  notice.classList.toggle("notice-error", isError);
  notice.classList.toggle("notice-success", !isError && Boolean(message));
}

function makeActionButton(label, className, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `button ${className}`;
  button.textContent = label;
  button.addEventListener("click", onClick);
  return button;
}

function renderUsers() {
  userList.replaceChildren();
  userCount.textContent = `${users.length} ${users.length === 1 ? "user" : "users"}`;

  if (users.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 3;
    cell.className = "empty-state";
    cell.textContent = "No users yet. Add the first one above.";
    row.append(cell);
    userList.append(row);
    return;
  }

  for (const user of users) {
    const row = document.createElement("tr");
    const nameCell = document.createElement("td");
    const emailCell = document.createElement("td");
    const actionsCell = document.createElement("td");
    const actions = document.createElement("div");
    actions.className = "row-actions";

    nameCell.textContent = `${user.first_name} ${user.last_name}`;
    emailCell.textContent = user.email;
    actions.append(
      makeActionButton("Edit", "button-small button-secondary", () => startEditing(user)),
      makeActionButton("Delete", "button-small button-danger", () => deleteUser(user))
    );
    actionsCell.append(actions);
    row.append(nameCell, emailCell, actionsCell);
    userList.append(row);
  }
}

async function loadUsers() {
  userCount.textContent = "Loading users...";
  try {
    users = await request("/api/users");
    renderUsers();
  } catch (error) {
    userCount.textContent = "Could not load users";
    userList.replaceChildren();
    showNotice(error.message, true);
  }
}

function startEditing(user) {
  editingUserId = user.id;
  form.elements.first_name.value = user.first_name;
  form.elements.last_name.value = user.last_name;
  form.elements.email.value = user.email;
  passwordInput.value = "";
  passwordInput.required = false;
  passwordInput.placeholder = "Leave blank to keep current password";
  document.querySelector("#password-help").textContent =
    "Leave blank to keep the current password, or enter at least 8 characters to change it.";
  formTitle.textContent = "Edit user";
  submitButton.textContent = "Save changes";
  cancelButton.hidden = false;
  showNotice("");
  form.elements.first_name.focus();
}

function resetForm() {
  editingUserId = null;
  form.reset();
  passwordInput.required = true;
  passwordInput.placeholder = "";
  document.querySelector("#password-help").textContent = "At least 8 characters.";
  formTitle.textContent = "Add a user";
  submitButton.textContent = "Add user";
  cancelButton.hidden = true;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const user = Object.fromEntries(formData.entries());
  if (editingUserId !== null && !user.password) {
    delete user.password;
  }

  try {
    const isEditing = editingUserId !== null;
    await request(
      isEditing ? `/api/users/${editingUserId}` : "/api/users",
      {
        method: isEditing ? "PUT" : "POST",
        body: JSON.stringify(user),
      }
    );
    resetForm();
    showNotice(isEditing ? "User updated." : "User created.");
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  }
});

async function deleteUser(user) {
  if (!window.confirm(`Delete ${user.first_name} ${user.last_name}?`)) {
    return;
  }

  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    if (editingUserId === user.id) {
      resetForm();
    }
    showNotice("User deleted.");
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  }
}

cancelButton.addEventListener("click", () => {
  resetForm();
  showNotice("");
});

document.querySelector("#refresh-button").addEventListener("click", loadUsers);
loadUsers();
