document.addEventListener("DOMContentLoaded", () => {
    if (window.AOS) {
        AOS.init({
            duration: 700,
            once: true,
            easing: "ease-out-cubic"
        });
    }

    document.querySelectorAll("[data-counter]").forEach((node) => {
        const target = Number.parseInt(node.dataset.counter || "0", 10);
        const duration = 900;
        const start = performance.now();

        function tick(now) {
            const progress = Math.min((now - start) / duration, 1);
            node.textContent = Math.floor(target * progress).toLocaleString();
            if (progress < 1) requestAnimationFrame(tick);
        }

        requestAnimationFrame(tick);
    });
});
