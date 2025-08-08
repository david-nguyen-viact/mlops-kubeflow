var pipeline_id = localStorage.getItem("pipeline_id");
var run_id = localStorage.getItem("run_id");
var tasks = [];

function showTaskInstances() {
    let html = ""
    for (var i = 0; i < tasks.length; i++) {
        if (tasks[i]["phase"] == "Skipped") {
            continue;
        }
        html += "<div class='task state-default' onclick='getLog(\"" + tasks[i]["id"] + "\")'>";
        html += "<b>" + tasks[i]["displayName"] + "</b> ";
        html += "<br>Phase: " + tasks[i]["phase"];
        html += ", Progress: <span>" + tasks[i]["progress"] + "</span>";
        html += "</div><span style='font-size: 30px; line-height: 80px;'>→</span>";
    }
    $("#task_instances").html(html);

}

function getAndShowTaskInstances() {
    $.get("/runs/" + run_id)
    .done(function( data ) {
        console.log(data);

        nodes = data["nodes"];
        tasks = [];
        for (var key in nodes) {
            if (nodes.hasOwnProperty(key)) {
                tasks.push(nodes[key]);
            }
        }

        let ordered_tasks = {};

        // Support only 1 flow pipeline now
        for (var i = 0; i < tasks.length; i++) {
            ordered_tasks[tasks[i]["id"]] = {
                "id": tasks[i]["id"],
                "upstream": null,
                "downstream": null
            };
        }
        for (var i = 0; i < tasks.length; i++) {
            if ("children" in tasks[i]) {
                let downtask = tasks[i]["children"][0];
                if (downtask) {
                    ordered_tasks[tasks[i]["id"]]["downstream"] = downtask;
                    ordered_tasks[downtask]["upstream"] = tasks[i]["id"];
                }
            }
        }

        // Find top tasks
        let top_task_id = null;
        for (const task in ordered_tasks) {
            if (ordered_tasks[task]["upstream"] == null) {
                top_task_id = task;
                break;
            }
        }

        // Add order
        let current = 0;
        ordered_tasks[top_task_id]["order"] = 0;
        while(ordered_tasks[top_task_id]["downstream"] != null) {
            top_task_id = ordered_tasks[top_task_id]["downstream"];
            ordered_tasks[top_task_id]["order"] = ++current;
        }

        tasks.sort((x, y) => {
            let a = ordered_tasks[x["id"]]["order"];
            let b = ordered_tasks[y["id"]]["order"];
            if (a > b) {
                return 1;
            } else if (a < b) {
                return -1;
            } else {
                return 0;
            }
        });

        // Remove first task
        tasks.shift();


        showTaskInstances();
    });
}

function getLog(task_id) {
    let url = "/runs/" + run_id + "/" + task_id + "/logs";
    $.get(url)
    .done(function( data ) {
        var $logs = $('#logs');
        $logs.val(data);
        $logs.scrollTop($logs[0].scrollHeight);
    });
}

function loadMinIOData() {
    $.get("/datasets")
    .done(function( data ) {
        console.log(data);
        let html = "";
        for (var i = 0; i < data["datasets"].length; i++) {
            html += '<option value="'+ data["datasets"][i]["name"] +'">' + data["datasets"][i]["name"] + '</option>';
        }
        $("#datasets").html(html);
    });
}

function trainModel() {
    let data = {
        "pipeline_name": "image_classification",
        "params": {
            "dataset": $("#dataset").val(),
            "train_val_ratio": $("#train_val_ratio").val(),
            "image_size": $("#image_size").val(),
            "num_epochs": $("#num_epochs").val(),
            "learning_rate": $("#learning_rate").val(),
            "batch_size": $("#batch_size").val()
        }
    };
    $("#logs").val("");
    $("#task_instances").html("");
    console.log(data);

    $.post( "/train", JSON.stringify(data), function(resp) {
        console.log(resp);
        pipeline_id = resp["pipeline_id"];
        localStorage.setItem("pipeline_id", pipeline_id);
        $("#pipeline_id").html(pipeline_id);

        run_id = resp["run_id"];
        localStorage.setItem("run_id", run_id);
        $("#run_id").html(run_id);
    })
    .fail(function(e) {
        alert( "Error: " + e );
    });

}

$(function() {
    $("#run_id").html(run_id);
    $("#pipeline_id").html(pipeline_id);
    setInterval(getAndShowTaskInstances, 2000); // Update graphs every 3 seconds
    // loadMinIOData();
});