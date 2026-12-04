
document.addEventListener("DOMContentLoaded", function () {

    // Connect to the notification WebSocket
    const protocol = window.location.protocol === "https:" ? "wss://" : "ws://";
    const notificationSocket = new WebSocket(
        protocol + window.location.host + "/ws/notifications/"
    );

    notificationSocket.onopen = function () {
        console.log("TaskFlow: Notification WebSocket connected.");
    };

    notificationSocket.onmessage = function (event) {
        const response = JSON.parse(event.data);

        if (response.type === "notification") {
            const notification = response.data;

            // Update notification badges
            document.querySelectorAll(".notification-count").forEach(function (badge) {
                const currentCount = parseInt(badge.textContent.trim()) || 0;
                badge.textContent = currentCount + 1;
                badge.style.display = "inline-flex";
            });

            // Display a live notification toast
            showNotificationToast(notification.message);
        }
    };

    notificationSocket.onclose = function () {
        console.log("TaskFlow: Notification WebSocket disconnected.");
    };

    notificationSocket.onerror = function (error) {
        console.error("TaskFlow notification WebSocket error:", error);
    };


    // Display notification toast
    function showNotificationToast(message) {

        let toast = document.getElementById("taskflow-toast");

        if (!toast) {
            toast = document.createElement("div");
            toast.id = "taskflow-toast";

            toast.style.cssText = `
                position: fixed;
                top: 85px;
                right: 25px;
                max-width: 340px;
                padding: 16px 20px;
                background: #ffffff;
                color: #252842;
                border-left: 4px solid #635bdb;
                border-radius: 10px;
                box-shadow: 0 8px 30px rgba(20, 20, 50, 0.14);
                z-index: 9999;
                font-size: 13px;
                line-height: 1.5;
            `;

            document.body.appendChild(toast);
        }

        toast.textContent = "New notification: " + message;
        toast.style.display = "block";

        clearTimeout(toast.hideTimer);

        toast.hideTimer = setTimeout(function () {
            toast.style.display = "none";
        }, 5000);
    }


    // Connect to project WebSocket when viewing a project
    const projectMatch = window.location.pathname.match(/^\/projects\/(\d+)\/$/);

    if (projectMatch) {

        const projectId = projectMatch[1];

        const projectSocket = new WebSocket(
            protocol + window.location.host + "/ws/projects/" + projectId + "/"
        );

        projectSocket.onopen = function () {
            console.log("TaskFlow: Project WebSocket connected.");
        };

        projectSocket.onmessage = function (event) {
            const response = JSON.parse(event.data);

            if (
                response.type === "task_created" ||
                response.type === "task_updated" ||
                response.type === "comment_added"
            ) {
                console.log("TaskFlow: Live project update received.", response.data);

                // Refresh the board so the latest activity appears
                window.location.reload();
            }
        };

        projectSocket.onclose = function () {
            console.log("TaskFlow: Project WebSocket disconnected.");
        };

        projectSocket.onerror = function (error) {
            console.error("TaskFlow project WebSocket error:", error);
        };
    }

});
