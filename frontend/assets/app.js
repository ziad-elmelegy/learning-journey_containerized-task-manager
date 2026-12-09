
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const tasksContainer = document.getElementById("tasks-container");
const message = document.getElementById("message");

async function apiRequest(path, options = {}) {
    const response = await fetch(`/api${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

async function loadTasks() {
    try {
        const tasks = await apiRequest("/tasks");

        tasksContainer.innerHTML = "";

        document.getElementById("task-count").textContent =
            `${tasks.length} Tasks`;

        document.getElementById("completed-count").textContent =
            `${tasks.filter(task => task.completed).length} Completed`;

        tasks.forEach(task => {
            const card = document.createElement("article");
            card.className = `task ${task.completed ? "completed" : ""}`;

            const content = document.createElement("div");
            const heading = document.createElement("h3");
            const description = document.createElement("p");

            heading.textContent = task.title;
            description.textContent = task.description || "";

            content.append(heading, description);

            const actions = document.createElement("div");
            actions.className = "task-actions";

            const completeButton = document.createElement("button");
            completeButton.className = "complete";
            completeButton.textContent = task.completed ? "Undo" : "Complete";

            completeButton.onclick = async () => {
                await apiRequest(`/tasks/${task.id}`, {
                    method: "PUT",
                    body: JSON.stringify({
                        completed: !task.completed
                    })
                });
                await loadTasks();
            };

            const deleteButton = document.createElement("button");
            deleteButton.className = "delete";
            deleteButton.textContent = "Delete";

            deleteButton.onclick = async () => {
                await apiRequest(`/tasks/${task.id}`, {
                    method: "DELETE"
                });
                await loadTasks();
            };

            actions.append(completeButton, deleteButton);
            card.append(content, actions);
            tasksContainer.appendChild(card);
        });

    } catch (error) {
        message.textContent = error.message;
    }
}

document.getElementById("add-task").addEventListener("click", async () => {
    const title = titleInput.value.trim();
    const description = descriptionInput.value.trim();

    try {
        await apiRequest("/tasks", {
            method: "POST",
            body: JSON.stringify({ title, description })
        });

        titleInput.value = "";
        descriptionInput.value = "";
        message.textContent = "";

        await loadTasks();

    } catch (error) {
        message.textContent = error.message;
    }
});

loadTasks();
