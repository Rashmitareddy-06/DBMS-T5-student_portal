document.addEventListener('DOMContentLoaded', () => {
    // Dark Mode Toggle
    const toggleBtn = document.getElementById('darkModeToggle');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            document.body.classList.toggle('dark-mode');
            const isDark = document.body.classList.contains('dark-mode');
            localStorage.setItem('darkMode', isDark ? 'enabled' : 'disabled');
            toggleBtn.innerHTML = isDark ? '☀️' : '🌙';
        });

        // Initialize state
        if (localStorage.getItem('darkMode') === 'enabled') {
            document.body.classList.add('dark-mode');
            toggleBtn.innerHTML = '☀️';
        } else {
            toggleBtn.innerHTML = '🌙';
        }
    }

    // Interactive Card Row highlighting (e.g. for low attendance)
    const attendanceCells = document.querySelectorAll('td.attendance-val');
    attendanceCells.forEach(cell => {
        const val = parseFloat(cell.innerText);
        if (val < 75) {
            cell.classList.add('danger-text');
        }
    });

    // Auto dismiss flash messages after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});
