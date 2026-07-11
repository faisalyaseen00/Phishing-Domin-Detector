function copyToClipboard(text) {
    navigator.clipboard.writeText(text);
    const toast = document.getElementById('toast');
    toast.style.opacity = 1;
    setTimeout(() => { toast.style.opacity = 0; }, 2000);
}

const searchInput = document.getElementById('searchInput');
const statusFilter = document.getElementById('statusFilter');
const sortAsc = document.getElementById('sortAsc');
const sortDesc = document.getElementById('sortDesc');
const tbody = document.querySelector('tbody');
const rows = Array.from(document.querySelectorAll('tbody tr'));

if (searchInput) {
    searchInput.addEventListener('input', filterTable);
}

if (statusFilter) {
    statusFilter.addEventListener('change', filterTable);
}

if (sortAsc) {
    sortAsc.addEventListener('click', () => sortTable('asc'));
}

if (sortDesc) {
    sortDesc.addEventListener('click', () => sortTable('desc'));
}

function filterTable() {
    if (!searchInput || !statusFilter) {
        return;
    }

    const search = searchInput.value.toLowerCase();
    const status = statusFilter.value;

    rows.forEach(row => {
        const domain = row.cells[0].innerText.toLowerCase();
        const registrar = row.cells[4].innerText.toLowerCase();
        const isPhishing = row.classList.contains('animate-pulse');

        const matchesSearch = domain.includes(search) || registrar.includes(search);
        const matchesStatus =
            status === "" ||
            (status === "phishing" && isPhishing) ||
            (status === "safe" && !isPhishing) ||
            (status === "suspicious" && !isPhishing); // Adjust if needed

        row.style.display = (matchesSearch && matchesStatus) ? '' : 'none';
    });
}

function sortTable(direction) {
    if (!tbody) {
        return;
    }

    const sortedRows = [...rows].sort((leftRow, rightRow) => {
        const leftValue = parseFloat(leftRow.dataset.sim || '0');
        const rightValue = parseFloat(rightRow.dataset.sim || '0');
        return direction === 'asc' ? leftValue - rightValue : rightValue - leftValue;
    });

    sortedRows.forEach(row => tbody.appendChild(row));
    filterTable();
}
