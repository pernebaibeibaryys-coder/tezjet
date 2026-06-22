// TezJet — Main JS

document.addEventListener('DOMContentLoaded', function () {
    // Mobile burger menu toggle
    const burgerBtn = document.getElementById('burgerBtn');
    const mainNav = document.getElementById('mainNav');

    if (burgerBtn && mainNav) {
        burgerBtn.addEventListener('click', function () {
            mainNav.classList.toggle('nav--open');
            burgerBtn.classList.toggle('active');
            document.body.classList.toggle('menu-open');
        });
    }

    // Меню сыртын басқанда жабу
    document.addEventListener('click', function (e) {
        const nav = document.getElementById('mainNav');
        const burger = document.getElementById('burgerBtn');
        if (nav && burger) {
            if (!nav.contains(e.target) && !burger.contains(e.target)) {
                nav.classList.remove('nav--open');
                burger.classList.remove('active');
                document.body.classList.remove('menu-open');
            }
        }
    });

    // Менюдегі сілтемені басқанда жабу
    const navLinks = document.querySelectorAll('.nav__link');
    navLinks.forEach(function(link) {
        link.addEventListener('click', function() {
            const nav = document.getElementById('mainNav');
            const burger = document.getElementById('burgerBtn');
            if (nav && burger) {
                nav.classList.remove('nav--open');
                burger.classList.remove('active');
                document.body.classList.remove('menu-open');
            }
        });
    });

    // Auto-hide flash messages after 5 seconds
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(function (flash) {
        setTimeout(function () {
            flash.style.transition = 'opacity .4s';
            flash.style.opacity = '0';
            setTimeout(() => flash.remove(), 400);
        }, 5000);
    });

    // Live price calculation on calculator page (instant feedback before submit)
    const weightInput = document.getElementById('weightInput');
    if (weightInput) {
        weightInput.addEventListener('input', function () {
            if (this.value < 0.1) this.value = 0.1;
        });
    }
});

// Copy tracking number to clipboard
function copyTrackingNumber(trackNum) {
    navigator.clipboard.writeText(trackNum).then(function () {
        alert('Трек-нөмір көшірілді: ' + trackNum);
    });
}