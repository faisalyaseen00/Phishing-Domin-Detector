// script.js - Interactivity for Phishing Domain Detector

document.addEventListener('DOMContentLoaded', () => {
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