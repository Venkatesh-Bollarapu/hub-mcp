document.getElementById("b").onclick = () => {
  chrome.runtime.sendMessage("send", (res) => {
    document.getElementById("s").textContent =
      res && res.ok ? "Connected!" : "Failed: " + (res ? res.reason : "no response");
  });
};