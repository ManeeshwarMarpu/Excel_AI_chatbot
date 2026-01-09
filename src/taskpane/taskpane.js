let chatHistory = [];
const BACKEND_URL = "http://127.0.0.1:8000"; // change after deployment

Office.onReady(() => {
  document.getElementById("askBtn").onclick = askQuestion;
  document.getElementById("uploadBtn").onclick = uploadPDF;
});

/* ---------------- Excel Helpers ---------------- */

async function getExcelData() {
  return Excel.run(async (context) => {
    const sheet = context.workbook.worksheets.getActiveWorksheet();
    const range = sheet.getUsedRange();
    range.load("values");
    await context.sync();
    return range.values;
  });
}

async function getWorkbookId() {
  return Excel.run(async (context) => {
    const props = context.workbook.properties;
    props.load("id");
    await context.sync();
    return props.id;
  });
}

/* ---------------- Chat Flow ---------------- */

async function askQuestion() {
  const input = document.getElementById("question");
  const text = input.value.trim();
  if (!text) return;

  // 1️⃣ Add user message
  chatHistory.push({ role: "user", content: text });
  renderChat();
  input.value = "";

  const excelData = await getExcelData();
  const workbookId = await getWorkbookId();

  const payload = {
    workbook_id: workbookId,
    messages: chatHistory,
    excel_data: excelData
  };

  // 2️⃣ Stream human response
  const aiText = await streamChatResponse(payload);

  // 3️⃣ Save assistant message
  chatHistory.push({ role: "assistant", content: aiText });

  // 4️⃣ Call automation endpoint (JSON ONLY)
  const res = await fetch(`${BACKEND_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const data = await res.json();

  // 5️⃣ Apply Excel actions silently
  if (data.actions?.length) {
    await applyExcelActions(data.actions);
  }
}

/* ---------------- Streaming ---------------- */

async function streamChatResponse(payload) {
  const chatWindow = document.getElementById("chatWindow");

  const aiBubble = document.createElement("div");
  aiBubble.className = "chat-ai";
  aiBubble.textContent = "";
  chatWindow.appendChild(aiBubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;

  const response = await fetch(`${BACKEND_URL}/chat-stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");

  let fullText = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    fullText += chunk;
    aiBubble.textContent += chunk;
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  return fullText;
}

/* ---------------- Excel Actions ---------------- */

async function applyExcelActions(actions) {
  await Excel.run(async (context) => {
    const sheet = context.workbook.worksheets.getActiveWorksheet();

    for (const action of actions) {
      if (action.type === "write") {
        sheet.getRange(`${action.column}${action.row}`).values = [[action.value]];
      }

      if (action.type === "write_formula") {
        sheet.getRange(action.cell).formulas = [[action.formula]];
      }

      if (action.type === "create_chart") {
        const range = sheet.getRange(action.dataRange);

        const seriesBy =
          action.seriesBy === "rows"
            ? Excel.ChartSeriesBy.rows
            : Excel.ChartSeriesBy.columns;

        let chartType;
        if (action.chartType === "bar") {
          chartType = Excel.ChartType.barClustered;
        } else if (action.chartType === "column") {
          chartType = Excel.ChartType.columnClustered;
        } else {
          chartType = Excel.ChartType.line;
        }

        const chart = sheet.charts.add(chartType, range, seriesBy);
        chart.title.text = action.title || "Chart";

        const start = sheet.getRange(action.targetCell);
        chart.setPosition(start, start.getOffsetRange(15, 8));
      }
    }

    await context.sync();
  });
}

/* ---------------- UI ---------------- */

function renderChat() {
  const chat = document.getElementById("chatWindow");
  chat.innerHTML = "";

  chatHistory.forEach(msg => {
    const div = document.createElement("div");
    div.className = msg.role === "user" ? "chat-user" : "chat-ai";
    div.textContent = msg.content;
    chat.appendChild(div);
  });

  chat.scrollTop = chat.scrollHeight;
}

/* ---------------- PDF Upload ---------------- */

async function uploadPDF() {
  const fileInput = document.getElementById("pdfUpload");
  const file = fileInput.files[0];
  if (!file) return alert("Select a PDF");

  const formData = new FormData();
  formData.append("file", file);

  await fetch(`${BACKEND_URL}/upload-pdf`, {
    method: "POST",
    body: formData
  });

  alert("PDF uploaded and indexed");
}
