// script.js - Interactivity for Phishing Domain Detector

document.addEventListener('DOMContentLoaded', () => {
  const header = document.querySelector('.page-shell-header');
  let lastScrollY = window.scrollY;

  const updateHeaderState = () => {
    if (!header) {
      return;
    }

    const currentScrollY = window.scrollY;
    const isAtTop = currentScrollY <= 8;
    const isScrollingDown = currentScrollY > lastScrollY;

    header.classList.toggle('is-scrolled', !isAtTop);
    header.classList.toggle('is-hidden', !isAtTop && isScrollingDown);

    lastScrollY = currentScrollY;
  };

  updateHeaderState();
  window.addEventListener('scroll', updateHeaderState, { passive: true });

  // Animate scan button on click
  const scanBtn = document.querySelector('button[type="submit"]');
  if (scanBtn) {
    scanBtn.addEventListener('click', (e) => {
      scanBtn.classList.add('scale-95');
      setTimeout(() => scanBtn.classList.remove('scale-95'), 150);
    });
  }

  // Placeholder: Show loading spinner on form submit (future enhancement)
  // const form = document.querySelector('form');
  // form.addEventListener('submit', (e) => {
  //   // Show spinner, hide button, etc.
  // });

  // Smooth scroll to features (if needed)
  // document.querySelector('#features-link').addEventListener('click', () => {
  //   document.querySelector('#features').scrollIntoView({ behavior: 'smooth' });
  // });
}); 