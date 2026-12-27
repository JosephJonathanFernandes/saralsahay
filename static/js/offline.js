// Register service worker + offline banner (kept separate from accessibility.js,
// and never stores profile/admin data - only a "last online" timestamp).
(function () {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }
  const banner = document.getElementById("offline-banner");
  if (!banner) return;
  const KEY = "ss-last-online";
  function showOffline() {
    const t = localStorage.getItem(KEY);
    const when = t ? new Date(+t).toLocaleString() : "unknown time";
    banner.querySelector("[data-offline-when]").textContent = when;
    banner.classList.remove("d-none");
  }
  function hideOffline() {
    localStorage.setItem(KEY, String(Date.now()));
    banner.classList.add("d-none");
  }
  window.addEventListener("online", hideOffline);
  window.addEventListener("offline", showOffline);
  if (!navigator.onLine) showOffline(); else hideOffline();
})();
