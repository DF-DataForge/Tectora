/* Medewerkersportaal: the running timer ticks and the active tab is kept in
   the URL, so a refresh (after Start/Stop or a new report) lands on the same
   tab. Plain script: nothing here needs the web client. */
(function () {
    "use strict";

    function pad(value) {
        return value < 10 ? "0" + value : "" + value;
    }

    function tickElapsed() {
        var nodes = document.querySelectorAll(".o_tectora_elapsed[data-start]");
        if (!nodes.length) {
            return;
        }
        var now = Date.now();
        nodes.forEach(function (node) {
            var start = Date.parse(node.dataset.start);
            if (isNaN(start)) {
                return;
            }
            var seconds = Math.max(0, Math.floor((now - start) / 1000));
            var hours = Math.floor(seconds / 3600);
            var minutes = Math.floor((seconds % 3600) / 60);
            var secs = seconds % 60;
            node.textContent = hours + ":" + pad(minutes) + ":" + pad(secs);
        });
    }

    function rememberTab() {
        var links = document.querySelectorAll('.o_tectora_tabs [data-bs-toggle="tab"][data-tab]');
        links.forEach(function (link) {
            link.addEventListener("shown.bs.tab", function () {
                try {
                    var url = new URL(window.location.href);
                    url.searchParams.set("tab", link.dataset.tab);
                    url.searchParams.delete("message");
                    url.searchParams.delete("error");
                    window.history.replaceState({}, "", url.toString());
                } catch (error) {
                    /* the URL API is unavailable: the tab still switches */
                }
                document.querySelectorAll(".o_tectora_tab_input").forEach(function (input) {
                    input.value = link.dataset.tab;
                });
            });
        });
    }

    /* "Mijn werkdag": a tap first asks the device for its position (a few
       seconds at most), then posts the log with it; without a position the
       log is posted all the same. */
    function workdayPosition() {
        document.querySelectorAll(".o_tectora_workday_form").forEach(function (form) {
            var sent = false;
            form.addEventListener("submit", function (event) {
                if (sent) {
                    return;
                }
                event.preventDefault();
                var button = event.submitter;
                var send = function () {
                    if (sent) {
                        return;
                    }
                    sent = true;
                    if (button && button.name) {
                        var input = document.createElement("input");
                        input.type = "hidden";
                        input.name = button.name;
                        input.value = button.value;
                        form.appendChild(input);
                    }
                    form.submit();
                };
                form.querySelectorAll('button[type="submit"]').forEach(function (other) {
                    other.disabled = true;
                });
                var hint = form.querySelector(".o_tectora_workday_hint");
                if (hint) {
                    hint.textContent = "Locatie bepalen...";
                }
                if (!navigator.geolocation) {
                    send();
                    return;
                }
                /* Never wait on the device longer than this. */
                window.setTimeout(send, 9000);
                navigator.geolocation.getCurrentPosition(function (position) {
                    form.querySelector('input[name="latitude"]').value = position.coords.latitude;
                    form.querySelector('input[name="longitude"]').value = position.coords.longitude;
                    form.querySelector('input[name="accuracy"]').value = position.coords.accuracy || "";
                    send();
                }, send, { enableHighAccuracy: true, timeout: 8000, maximumAge: 30000 });
            });
        });
    }

    /* On a phone the tabs are one row that scrolls sideways: keep the
       active one in view. */
    function showActiveTab() {
        var active = document.querySelector(".o_tectora_tabs .nav-link.active");
        if (active && active.scrollIntoView) {
            active.scrollIntoView({ block: "nearest", inline: "center" });
        }
        document.querySelectorAll('.o_tectora_tabs [data-bs-toggle="tab"]').forEach(function (link) {
            link.addEventListener("shown.bs.tab", function () {
                link.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
            });
        });
    }

    function confirmStop() {
        var form = document.querySelector(".o_tectora_stop_form");
        if (!form) {
            return;
        }
        form.addEventListener("submit", function (event) {
            var checked = form.querySelectorAll('input[name="employee_ids"]:checked');
            if (!checked.length) {
                event.preventDefault();
                var warning = form.querySelector(".o_tectora_stop_warning");
                if (warning) {
                    warning.classList.remove("d-none");
                }
            }
        });
    }

    function start() {
        if (!document.querySelector(".o_tectora_portal")) {
            return;
        }
        tickElapsed();
        window.setInterval(tickElapsed, 1000);
        rememberTab();
        confirmStop();
        workdayPosition();
        showActiveTab();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }
})();
