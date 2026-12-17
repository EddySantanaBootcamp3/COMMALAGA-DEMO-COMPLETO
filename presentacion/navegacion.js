// Navegación local: sin librerías, red ni transiciones automáticas.
const slides = Array.from(document.querySelectorAll('.slide'));
const previous = document.querySelector('#prev');
const next = document.querySelector('#next');
let current = 0;

function showSlide(index) {
  current = Math.max(0, Math.min(slides.length - 1, index));
  slides.forEach((slide, position) => {
    slide.classList.toggle('active', position === current);
    slide.setAttribute('aria-hidden', String(position !== current));
  });
  document.querySelector('#position').textContent = `${current + 1} / ${slides.length}`;
  document.title = `COMMALAGA · Diapositiva ${current + 1}`;
  previous.disabled = current === 0;
  next.disabled = current === slides.length - 1;
  window.scrollTo(0, 0);
}
previous.addEventListener('click', () => showSlide(current - 1));
next.addEventListener('click', () => showSlide(current + 1));
document.addEventListener('keydown', (event) => {
  if (event.key === 'ArrowRight') showSlide(current + 1);
  if (event.key === 'ArrowLeft') showSlide(current - 1);
  if (event.key === 'Home') showSlide(0);
  if (event.key === 'End') showSlide(slides.length - 1);
});
showSlide(0);
