(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Close" : "Menu";
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.textContent = "Menu";
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.textContent = "Menu";
        toggle.focus();
      }
    });
  }

  var chips = document.querySelectorAll(".filters button");
  var cards = document.querySelectorAll(".project");
  var groups = document.querySelectorAll(".project-group");
  var empty = document.querySelector(".empty-filter");
  var status = document.querySelector("#filter-status");
  if (!chips.length) return;

  function apply(filter) {
    var shown = 0;
    cards.forEach(function (card) {
      var areas = (card.getAttribute("data-areas") || "").split(/\s+/);
      var on = filter === "all" || areas.indexOf(filter) !== -1;
      card.hidden = !on;
      if (on) shown += 1;
    });
    groups.forEach(function (group) {
      group.hidden = !group.querySelector(".project:not([hidden])");
    });
    if (empty) empty.hidden = shown !== 0;
    if (status) {
      status.textContent = shown === 1 ? "Showing 1 project." : "Showing " + shown + " projects.";
    }
  }

  chips.forEach(function (btn) {
    btn.addEventListener("click", function () {
      chips.forEach(function (other) { other.setAttribute("aria-pressed", "false"); });
      btn.setAttribute("aria-pressed", "true");
      apply(btn.getAttribute("data-filter") || "all");
    });
  });
})();
