// 1. Show only the fields of the chosen category
const category = document.getElementById("category");

function showFields() {
  document.querySelectorAll("fieldset").forEach(function (group) {
    const chosen = group.dataset.category === category.value;
    group.hidden = !chosen;     // hide the other groups
    group.disabled = !chosen;   // disabled fields are not sent to Flask
  });
}
category.addEventListener("change", showFields);
showFields();                   // run once when the page opens

// 2. Copy SKU buttons
document.querySelectorAll(".copy").forEach(function (button) {
  button.addEventListener("click", async function () {
    const label = button.textContent;
    try {
      await navigator.clipboard.writeText(button.dataset.sku);
      button.textContent = "Copied";
    } catch (error) {
      // Some browsers block copying; show the SKU so it can be copied by hand
      prompt("Copy this SKU:", button.dataset.sku);
    }
    setTimeout(function () { button.textContent = label; }, 1500);
  });
});

// 3. Search and filter the product table
const search = document.getElementById("search");
const filter = document.getElementById("filter");
const rows = document.querySelectorAll("tbody tr");

function filterTable() {
  let visible = 0;
  rows.forEach(function (row) {
    const matchesText = row.dataset.text.includes(search.value.trim().toLowerCase());
    const matchesCategory = filter.value === "" || row.dataset.category === filter.value;
    row.hidden = !(matchesText && matchesCategory);
    if (!row.hidden) { visible++; }
  });
  document.getElementById("no-rows").hidden = visible > 0;
}
search.addEventListener("input", filterTable);
filter.addEventListener("change", filterTable);

// 4. Ask before deleting
document.querySelectorAll(".delete").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!confirm("Delete this product?")) { event.preventDefault(); }
  });
});
