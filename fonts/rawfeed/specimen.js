const text = document.querySelector('#text');
const ligature = document.querySelector('#ligature');
function updateLigature() {
  text.style.fontFeatureSettings = '"dlig" ' + Number(ligature.checked);
}
ligature.addEventListener('change', updateLigature);
updateLigature();

const animation = document.querySelector('.animation');
animation.addEventListener('click', () => {
  const expanded = animation.getAttribute('aria-pressed') === 'true';
  animation.setAttribute('aria-pressed', String(!expanded));
  animation.toggleAttribute('data-collapsed', expanded);
});
animation.addEventListener('pointerleave', () => animation.removeAttribute('data-collapsed'));
animation.addEventListener('blur', () => animation.removeAttribute('data-collapsed'));
