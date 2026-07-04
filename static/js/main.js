// Main JS — general utilities
(function () {
    // Auto-dismiss flash messages after 5 seconds
    setTimeout(function () {
        document.querySelectorAll('.message').forEach(function (el) {
            el.style.transition = 'opacity 0.5s';
            el.style.opacity = '0';
            setTimeout(() => el.remove(), 500);
        });
    }, 5000);
})();
