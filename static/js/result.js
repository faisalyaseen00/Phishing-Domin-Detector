function copyToClipboard(text) {
    navigator.clipboard.writeText(text);
    const toast = document.getElementById('toast');
    toast.style.opacity = 1;
    setTimeout(() => { toast.style.opacity = 0; }, 2000);
}

const searchInput = document.getElementById('searchInput');
const statusFilter = document.getElementById('statusFilter');
const rows = document.querySelectorAll('tbody tr');

searchInput.addEventListener('input', filterTable);
statusFilter.addEventListener('change', filterTable);

function filterTable() {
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
