document.addEventListener('DOMContentLoaded', () => {
    const buttons = document.querySelectorAll('button[type="submit"], .btn');
    buttons.forEach((button) => {
        button.addEventListener('click', () => {
            if (!button.dataset.loadingBound) {
                button.dataset.loadingBound = 'true';
                const originalText = button.innerHTML;
                button.innerHTML = '<span class="loading"></span>Processing';
                setTimeout(() => {
                    button.innerHTML = originalText;
                }, 1200);
            }
        });
    });
});
